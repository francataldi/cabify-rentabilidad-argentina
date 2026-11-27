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
    "VW Voyage": 90,
    "VW Gol": 80,
    "Nissan Versa": 105,
    "Ford Ka": 85,
    "Ford Fiesta": 90,
    "Fiat Siena": 80,
    "Peugeot 208": 110,
}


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
        seguro_mensual = max(precio_compra_ars * p["seguro_pct_mensual"], p["seguro_piso_ars"])

    patente_mensual = (precio_compra_ars * p["valor_fiscal_pct"] * p["patente_pct_anual"]) / 12

    costos_totales = costo_combustible + amortizacion_mensual + mantenimiento_mensual + seguro_mensual + patente_mensual

    ganancia_neta_ars = ingreso_neto_cabify - costos_totales
    ganancia_neta_usd = ganancia_neta_ars / tipo_cambio

    payback_meses = precio_compra_ars / ganancia_neta_ars if ganancia_neta_ars > 0 else float("inf")

    return {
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
        "payback_meses": payback_meses,
        "km_mensuales": km_mensuales,
    }
