import numpy as np

AÑO_DE_LOS_DATOS = 2026
ANTIGUEDAD_MAXIMA_CABIFY = 10
COSTO_EQUIPO_GNC_USD = 1_200

PARAMETROS = {
    "ingreso_bruto_mensual_ars": 2_000_000,
    "comision_cabify": 0.125,
    "km_diarios": 150,
    "dias_laborales_mes": 26,
    "precio_nafta_ars_litro": 2034,
    "precio_gnc_ars_m3": 500,
    "seguro_pct_mensual": 0.012,
    "seguro_piso_ars": 140_000,
    "patente_pct_anual": 0.045,
    "valor_fiscal_pct": 0.80,
    "vida_util_km": 300_000,
    "valor_residual_pct": 0.35,
}


MANTENIMIENTO_POR_KM_ARS = {
    "Toyota Etios": 95,
    "Toyota Corolla": 120,
    "Toyota Yaris": 100,
    "Chevrolet Prisma": 90,
    "Chevrolet Onix Plus": 95,
    "Fiat Cronos": 85,
    "Renault Logan": 85,
    "VW Virtus": 100,
    "VW Polo": 100,
    "VW Voyage": 90,
    "VW Gol": 80,
    "Nissan Versa": 105,
    "Ford Ka": 85,
    "Ford Fiesta": 90,
    "Fiat Siena": 80,
    "Peugeot 208": 110,
}


CONSUMO_L_100KM = {
    "Toyota Etios": 8.5,
    "Toyota Corolla": 9.0,
    "Toyota Yaris": 8.0,
    "Chevrolet Prisma": 8.5,
    "Chevrolet Onix Plus": 7.8,
    "Renault Logan": 8.0,
    "Nissan Versa": 9.0,
    "VW Virtus": 8.5,
    "VW Polo": 7.5,
    "VW Voyage": 9.5,
    "VW Gol": 9.0,
    "Ford Ka": 8.0,
    "Ford Fiesta": 9.0,
    "Fiat Siena": 9.5,
    "Fiat Cronos": 8.4,
    "Peugeot 208": 7.5,
}


TIENE_GNC = {
    "Toyota Etios": False,
    "Toyota Corolla": False,
    "Toyota Yaris": False,
    "Chevrolet Prisma": True,
    "Chevrolet Onix Plus": False,
    "Renault Logan": True,
    "Nissan Versa": False,
    "VW Virtus": False,
    "VW Polo": False,
    "VW Voyage": True,
    "VW Gol": True,
    "Ford Ka": False,
    "Ford Fiesta": False,
    "Fiat Siena": True,
    "Fiat Cronos": True,
    "Peugeot 208": False,
}


def años_de_habilitacion_restantes(año, año_actual=AÑO_DE_LOS_DATOS, antiguedad_maxima=ANTIGUEDAD_MAXIMA_CABIFY):
    return np.maximum(año + antiguedad_maxima - año_actual, 0)


def recupera_a_tiempo(payback_meses, años_habilitacion, km_actuales, km_mensuales, vida_util_km=PARAMETROS["vida_util_km"]):
    km_al_recuperar = km_actuales + payback_meses * km_mensuales
    return (payback_meses <= años_habilitacion * 12) & (km_al_recuperar <= vida_util_km)


def _escalar_si_corresponde(valor):
    if isinstance(valor, (np.ndarray, np.generic)) and np.ndim(valor) == 0:
        return valor.item()
    return valor


def calcular_rentabilidad(precio_compra_usd, consumo_l_100km, tiene_gnc, tipo_cambio, costo_mantenimiento_km=0.0, parametros=PARAMETROS):
    p = parametros

    ingreso_neto_cabify = p["ingreso_bruto_mensual_ars"] * (1 - p["comision_cabify"])

    km_mensuales = p["km_diarios"] * p["dias_laborales_mes"]

    if tiene_gnc:
        consumo_gnc_m3 = (km_mensuales / 100) * 10
        costo_combustible = consumo_gnc_m3 * p["precio_gnc_ars_m3"]
    else:
        litros_mes = (km_mensuales / 100) * consumo_l_100km
        costo_combustible = litros_mes * p["precio_nafta_ars_litro"]

    precio_compra_ars = precio_compra_usd * tipo_cambio
    valor_residual_ars = precio_compra_ars * p["valor_residual_pct"]
    amortizacion_mensual = ((precio_compra_ars - valor_residual_ars) / p["vida_util_km"]) * km_mensuales

    mantenimiento_mensual = costo_mantenimiento_km * km_mensuales

    seguro_mensual = p.get("seguro_mensual_ars")
    if seguro_mensual is None:
        seguro_mensual = np.maximum(precio_compra_ars * p["seguro_pct_mensual"], p["seguro_piso_ars"])

    patente_mensual = (precio_compra_ars * p["valor_fiscal_pct"] * p["patente_pct_anual"]) / 12

    costos_totales = costo_combustible + amortizacion_mensual + mantenimiento_mensual + seguro_mensual + patente_mensual

    ganancia_neta_ars = ingreso_neto_cabify - costos_totales
    ganancia_neta_usd = ganancia_neta_ars / tipo_cambio
    flujo_caja_ars = ganancia_neta_ars + amortizacion_mensual

    with np.errstate(divide="ignore", invalid="ignore"):
        payback_meses = np.where(ganancia_neta_ars > 0, precio_compra_ars / flujo_caja_ars, np.inf)

    resultado = {
        "precio_compra_usd": precio_compra_usd,
        "ingreso_neto_cabify_ars": ingreso_neto_cabify,
        "costo_combustible_ars": costo_combustible,
        "amortizacion_mensual_ars": amortizacion_mensual,
        "mantenimiento_mensual_ars": mantenimiento_mensual,
        "seguro_mensual_ars": seguro_mensual,
        "patente_mensual_ars": patente_mensual,
        "valor_residual_ars": valor_residual_ars,
        "costos_totales_ars": costos_totales,
        "ganancia_neta_ars": ganancia_neta_ars,
        "ganancia_neta_usd": ganancia_neta_usd,
        "flujo_caja_usd": flujo_caja_ars / tipo_cambio,
        "payback_meses": payback_meses,
        "km_mensuales": km_mensuales,
    }
    return {k: _escalar_si_corresponde(v) for k, v in resultado.items()}
