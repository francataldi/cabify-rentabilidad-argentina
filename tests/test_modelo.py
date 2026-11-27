import math

import pytest

from src.modelo import MANTENIMIENTO_POR_KM_ARS, PARAMETROS, calcular_rentabilidad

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


def test_sin_ganancia_el_payback_es_infinito():
    r = calcular_rentabilidad(200_000, 12.0, False, TC, 200)
    assert r["ganancia_neta_ars"] < 0
    assert math.isinf(r["payback_meses"])


def test_mantener_cuesta_mas_quita_ganancia():
    barato = calcular_rentabilidad(9000, 7.0, True, TC, min(MANTENIMIENTO_POR_KM_ARS.values()))
    caro = calcular_rentabilidad(9000, 7.0, True, TC, max(MANTENIMIENTO_POR_KM_ARS.values()))
    assert caro["ganancia_neta_ars"] < barato["ganancia_neta_ars"]
