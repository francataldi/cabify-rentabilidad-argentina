import math

import numpy as np
import pytest

from src.modelo import (
    CONSUMO_L_100KM,
    MANTENIMIENTO_POR_KM_ARS,
    PARAMETROS,
    TIENE_GNC,
    años_de_habilitacion_restantes,
    calcular_rentabilidad,
    recupera_a_tiempo,
)

TC = 1420.0


def test_la_ganancia_es_ingreso_neto_menos_costos():
    r = calcular_rentabilidad(9000, 7.0, True, TC, 80)
    costos = r["costo_combustible_ars"] + r["amortizacion_mensual_ars"] + r["mantenimiento_mensual_ars"] + r["seguro_mensual_ars"] + r["patente_mensual_ars"]
    assert r["costos_totales_ars"] == pytest.approx(costos)
    assert r["ganancia_neta_ars"] == pytest.approx(r["ingreso_neto_cabify_ars"] - costos)
    assert r["ganancia_neta_usd"] == pytest.approx(r["ganancia_neta_ars"] / TC)


def test_ingreso_neto_descuenta_la_comision():
    r = calcular_rentabilidad(9000, 7.0, False, TC)
    assert r["ingreso_neto_cabify_ars"] == pytest.approx(PARAMETROS["ingreso_bruto_mensual_ars"] * (1 - PARAMETROS["comision_cabify"]))
    assert r["km_mensuales"] == PARAMETROS["km_diarios"] * PARAMETROS["dias_laborales_mes"]


def test_el_gnc_gasta_menos_combustible_que_la_nafta():
    gnc = calcular_rentabilidad(9000, 7.0, True, TC)
    nafta = calcular_rentabilidad(9000, 7.0, False, TC)
    assert gnc["costo_combustible_ars"] < nafta["costo_combustible_ars"]
    assert gnc["ganancia_neta_ars"] > nafta["ganancia_neta_ars"]


def test_la_amortizacion_solo_cubre_lo_que_pierde_el_auto():
    r = calcular_rentabilidad(10000, 7.0, True, TC)
    precio = 10000 * TC
    perdida = precio * (1 - PARAMETROS["valor_residual_pct"])
    assert r["amortizacion_mensual_ars"] == pytest.approx(perdida / PARAMETROS["vida_util_km"] * r["km_mensuales"])


def test_el_seguro_no_baja_del_piso():
    barato = calcular_rentabilidad(2000, 7.0, True, TC)
    caro = calcular_rentabilidad(30000, 7.0, True, TC)
    assert barato["seguro_mensual_ars"] == PARAMETROS["seguro_piso_ars"]
    assert caro["seguro_mensual_ars"] == pytest.approx(30000 * TC * PARAMETROS["seguro_pct_mensual"])


def test_el_seguro_elegido_en_el_dashboard_manda():
    parametros = {**PARAMETROS, "seguro_mensual_ars": 99_000}
    r = calcular_rentabilidad(30000, 7.0, True, TC, parametros=parametros)
    assert r["seguro_mensual_ars"] == 99_000


def test_el_payback_no_descuenta_el_desgaste_del_auto():
    r = calcular_rentabilidad(10000, 7.0, True, TC, 80)
    flujo = r["ganancia_neta_ars"] + r["amortizacion_mensual_ars"]
    assert r["flujo_caja_usd"] == pytest.approx(flujo / TC)
    assert r["payback_meses"] == pytest.approx(10000 * TC / flujo)


def test_sin_ganancia_el_payback_es_infinito():
    r = calcular_rentabilidad(200_000, 12.0, False, TC, 200)
    assert r["ganancia_neta_ars"] < 0
    assert math.isinf(r["payback_meses"])


def test_mantener_cuesta_mas_quita_ganancia():
    barato = calcular_rentabilidad(9000, 7.0, True, TC, min(MANTENIMIENTO_POR_KM_ARS.values()))
    caro = calcular_rentabilidad(9000, 7.0, True, TC, max(MANTENIMIENTO_POR_KM_ARS.values()))
    assert caro["ganancia_neta_ars"] < barato["ganancia_neta_ars"]


def test_todos_los_modelos_tienen_consumo_gnc_y_mantenimiento():
    assert set(CONSUMO_L_100KM) == set(TIENE_GNC) == set(MANTENIMIENTO_POR_KM_ARS)


def test_con_arrays_da_lo_mismo_que_escenario_por_escenario():
    nafta = np.array([1800.0, 2034.0, 2400.0])
    km = np.array([120.0, 150.0, 190.0])
    ingreso = np.array([1_500_000.0, 2_000_000.0, 2_600_000.0])
    tc = np.array([1300.0, 1420.0, 1600.0])
    escenarios = {**PARAMETROS, "precio_nafta_ars_litro": nafta, "km_diarios": km, "ingreso_bruto_mensual_ars": ingreso}
    vectorizado = calcular_rentabilidad(9000, 8.0, False, tc, 90, escenarios)
    for i in range(3):
        escenario = {**PARAMETROS, "precio_nafta_ars_litro": nafta[i], "km_diarios": km[i], "ingreso_bruto_mensual_ars": ingreso[i]}
        uno = calcular_rentabilidad(9000, 8.0, False, tc[i], 90, escenario)
        assert vectorizado["ganancia_neta_usd"][i] == pytest.approx(uno["ganancia_neta_usd"])
        assert vectorizado["seguro_mensual_ars"][i] == pytest.approx(uno["seguro_mensual_ars"])


def test_con_arrays_el_payback_es_infinito_donde_se_pierde_plata():
    ingreso = np.array([300_000.0, 2_000_000.0])
    escenarios = {**PARAMETROS, "ingreso_bruto_mensual_ars": ingreso}
    r = calcular_rentabilidad(9000, 8.0, True, TC, 80, escenarios)
    assert math.isinf(r["payback_meses"][0])
    assert math.isfinite(r["payback_meses"][1])


def test_años_de_habilitacion_cuenta_hasta_los_10_años_y_no_baja_de_cero():
    assert años_de_habilitacion_restantes(2020, año_actual=2026) == 4
    assert años_de_habilitacion_restantes(2016, año_actual=2026) == 0
    assert años_de_habilitacion_restantes(2010, año_actual=2026) == 0
    assert list(años_de_habilitacion_restantes(np.array([2018, 2025]), año_actual=2026)) == [2, 9]


def test_recupera_a_tiempo_exige_habilitacion_y_vida_util():
    assert recupera_a_tiempo(20, años_habilitacion=4, km_actuales=100_000, km_mensuales=3_900)
    assert not recupera_a_tiempo(20, años_habilitacion=1, km_actuales=100_000, km_mensuales=3_900)
    assert not recupera_a_tiempo(78, años_habilitacion=8, km_actuales=22_000, km_mensuales=3_900)
    assert not recupera_a_tiempo(math.inf, años_habilitacion=9, km_actuales=0, km_mensuales=3_900)


def test_recupera_a_tiempo_acepta_arrays():
    payback = np.array([20.0, 78.0])
    assert list(recupera_a_tiempo(payback, np.array([4, 8]), np.array([100_000, 22_000]), 3_900)) == [True, False]
