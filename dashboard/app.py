import math
import os
import sys

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.modelo import (
    CONSUMO_L_100KM,
    COSTO_EQUIPO_GNC_USD,
    MANTENIMIENTO_POR_KM_ARS,
    PARAMETROS,
    TIENE_GNC,
    años_de_habilitacion_restantes,
    calcular_rentabilidad,
    recupera_a_tiempo,
)
from src.precios_combustible import get_precios_combustible
from src.tipo_cambio import get_tipo_cambio

RUTA_DATOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "precios_autos_procesado.csv")

st.set_page_config(page_title="Cabify Rentabilidad Argentina", page_icon="🚗", layout="wide")

st.title("🚗 ¿Qué auto es más rentable para Cabify en Argentina?")
st.markdown("""
Analizá la rentabilidad de 16 modelos de autos usados para trabajar en Cabify en AMBA.
Ajustá los parámetros según tu situación y obtené un ranking personalizado.
""")

st.info("""
⚠️ **Importante antes de usar este análisis:**
Este estudio analiza autos **usados** del mercado argentino scrapeados de MercadoLibre.
Los precios de compra corresponden al **valor mediano de mercado** para cada modelo,
no a unidades 0km. Comprar un auto más caro o más nuevo que el mediano del análisis
va a reducir significativamente la rentabilidad estimada.
Más abajo podés ver las características del auto "tipo" analizado para cada modelo.
""")

st.divider()


@st.cache_data(ttl=3600)
def get_tipo_cambio_cached():
    return get_tipo_cambio()


TIPO_CAMBIO = get_tipo_cambio_cached()


@st.cache_data(ttl=3600)
def get_precios_combustible_cached():
    return get_precios_combustible()


precios_comb = get_precios_combustible_cached()
PRECIO_NAFTA_AUTO = precios_comb["nafta_super"]
PRECIO_GNC_AUTO = precios_comb["gnc"]

st.caption(
    f"💱 Dólar blue: \\${TIPO_CAMBIO:,.0f} ARS | ⛽ Nafta Súper CABA: \\${PRECIO_NAFTA_AUTO:,.0f} ARS/litro — actualizados automáticamente"
)
st.caption(
    "📅 Los precios de los autos son de avisos de mayo de 2026, pasados a dólares a \\$1.400 (el blue de ese mes). "
    "No se actualizan con el dólar del día."
)


@st.cache_data
def cargar_datos():
    return pd.read_csv(RUTA_DATOS)


df = cargar_datos()
precio_mediano = df.groupby("modelo")["precio_usd"].median()
km_mediano = df.groupby("modelo")["km_num"].median()
año_mediano = df.groupby("modelo")["año"].median().astype(int)
años_habilitacion = años_de_habilitacion_restantes(año_mediano)

consumo_por_modelo = CONSUMO_L_100KM
tiene_gnc = TIENE_GNC

st.sidebar.header("⚙️ Configurá tu escenario")

st.sidebar.markdown("**💵 Ingreso bruto mensual (ARS)**")
st.sidebar.caption("Total facturado a Cabify antes de descontar la comisión del 12,5%. No es lo que te depositan — es lo que generás en viajes.")
ingreso_bruto = st.sidebar.slider(
    "Ingreso bruto mensual", min_value=1_000_000, max_value=3_500_000, value=2_000_000, step=100_000, format="$%d", label_visibility="collapsed"
)

st.sidebar.markdown("**🛣️ Km diarios trabajados**")
st.sidebar.caption("Kilómetros que recorrés en un día de trabajo completo, incluyendo viajes con pasajero y traslados en vacío.")
km_diarios = st.sidebar.slider("Km diarios", min_value=80, max_value=250, value=150, step=10, label_visibility="collapsed")

st.sidebar.markdown("**⛽ Precio nafta super (ARS/litro)**")
st.sidebar.caption("Precio actual de la nafta super en tu zona. Consultá en surtidores.com.ar.")
precio_nafta = st.sidebar.slider(
    "Precio nafta", min_value=700, max_value=3000, value=int(PRECIO_NAFTA_AUTO), step=50, format="$%d", label_visibility="collapsed"
)

st.sidebar.markdown("**🔵 Precio GNC (ARS/m³)**")
st.sidebar.caption("Precio del metro cúbico de GNC en tu zona.")
precio_gnc = st.sidebar.slider("Precio GNC", min_value=150, max_value=1000, value=int(PRECIO_GNC_AUTO), step=10, format="$%d", label_visibility="collapsed")

st.sidebar.markdown("**🛡️ Seguro mensual (ARS)**")
st.sidebar.caption(
    "Por defecto el seguro todo riesgo se calcula según el valor de cada auto (1,2% mensual, con piso de $140.000), igual que en el análisis. "
    "Si ya tenés una cotización, destildá la opción y cargala."
)
seguro_proporcional = st.sidebar.checkbox("Calcularlo según el valor de cada auto", value=True)
seguro = None
if not seguro_proporcional:
    seguro = st.sidebar.slider("Seguro mensual", min_value=80_000, max_value=800_000, value=180_000, step=10_000, format="$%d", label_visibility="collapsed")

st.sidebar.markdown("**🔧 GNC**")
st.sidebar.caption(
    "Por defecto solo los modelos que suelen venir con GNC lo usan. "
    f"Tildalo para instalarle el equipo a todos los demás (suma USD {COSTO_EQUIPO_GNC_USD:,} al precio)."
)
instalar_gnc = st.sidebar.checkbox("Instalarle GNC a todos", value=False)

st.sidebar.markdown("**📅 Antigüedad y km máximos**")
st.sidebar.caption(
    "Cabify acepta autos de hasta 10 años y el modelo supone una vida útil de 300.000 km. "
    "Un auto que llega a cualquiera de los dos límites antes de recuperar lo que pagaste no conviene, aunque gane bien por mes."
)
solo_recuperan = st.sidebar.checkbox("Rankear solo los que recuperan la inversión a tiempo", value=True)

st.sidebar.divider()
st.sidebar.header("👤 Tu perfil")

perfiles_desc = {
    "Maximizador 💰": "Tengo capital disponible y quiero maximizar mi ganancia mensual sin importar el riesgo.",
    "Conservador 🛡️": "Prefiero ganancias estables y predecibles. Me preocupa más no perder que ganar mucho.",
    "Capital limitado 💵": "Mi presupuesto es acotado. Necesito recuperar la inversión rápido y entrar barato.",
}

perfil = st.sidebar.radio("¿Qué priorizás?", list(perfiles_desc.keys()))
st.sidebar.info(perfiles_desc[perfil])

p = PARAMETROS.copy()
p["ingreso_bruto_mensual_ars"] = ingreso_bruto
p["km_diarios"] = km_diarios
p["precio_nafta_ars_litro"] = precio_nafta
p["precio_gnc_ars_m3"] = precio_gnc
if seguro is not None:
    p["seguro_mensual_ars"] = seguro


def calcular_autos(con_equipo_gnc):
    resultados = []
    for modelo in consumo_por_modelo:
        equipo = COSTO_EQUIPO_GNC_USD if con_equipo_gnc and not tiene_gnc[modelo] else 0
        r = calcular_rentabilidad(
            precio_compra_usd=precio_mediano[modelo] + equipo,
            consumo_l_100km=consumo_por_modelo[modelo],
            tiene_gnc=tiene_gnc[modelo] or con_equipo_gnc,
            tipo_cambio=TIPO_CAMBIO,
            costo_mantenimiento_km=MANTENIMIENTO_POR_KM_ARS[modelo],
            parametros=p,
        )
        r["modelo"] = modelo
        r["tiene_gnc"] = tiene_gnc[modelo] or con_equipo_gnc
        r["años_habilitacion"] = int(años_habilitacion[modelo])
        r["recupera_a_tiempo"] = bool(recupera_a_tiempo(r["payback_meses"], r["años_habilitacion"], km_mediano[modelo], r["km_mensuales"]))
        resultados.append(r)
    return pd.DataFrame(resultados).set_index("modelo")


usa_gnc = {m: tiene_gnc[m] or instalar_gnc for m in consumo_por_modelo}
como_vienen = calcular_autos(False)
con_gnc = calcular_autos(True)
df_res = con_gnc if instalar_gnc else como_vienen

hay_ganancia_positiva = (df_res["ganancia_neta_usd"] > 0).any()

if not hay_ganancia_positiva:
    st.error("""
    ⚠️ **Escenario inviable:** con los parámetros actuales ningún auto genera ganancia positiva.
    Los costos superan los ingresos. Probá aumentar el ingreso bruto o reducir los km diarios.
    """)
    st.stop()


def minmax(serie):
    if serie.max() == serie.min():
        return pd.Series(50, index=serie.index)
    return (serie - serie.min()) / (serie.max() - serie.min()) * 100


df_pos = df_res[df_res["ganancia_neta_usd"] > 0].copy()
if solo_recuperan:
    a_tiempo = df_pos[df_pos["recupera_a_tiempo"]]
    if a_tiempo.empty:
        st.warning(
            "Con estos parámetros ningún auto recupera la inversión a tiempo. Muestro el ranking de todos los que dan ganancia."
        )
    else:
        df_pos = a_tiempo.copy()

scores = pd.DataFrame(index=df_res.index)
scores["rentabilidad"] = minmax(df_res["ganancia_neta_usd"])
scores["accesibilidad"] = minmax(-df_res["precio_compra_usd"])
scores["rendimiento"] = minmax(df_res["ganancia_neta_usd"] / df_res["precio_compra_usd"])
scores["habilitacion"] = minmax(df_res["años_habilitacion"])

pesos_perfil = {
    "Maximizador 💰": {"rentabilidad": 0.50, "accesibilidad": 0.05, "rendimiento": 0.25, "habilitacion": 0.20},
    "Conservador 🛡️": {"rentabilidad": 0.25, "accesibilidad": 0.20, "rendimiento": 0.30, "habilitacion": 0.25},
    "Capital limitado 💵": {"rentabilidad": 0.15, "accesibilidad": 0.40, "rendimiento": 0.30, "habilitacion": 0.15},
}

pesos = pesos_perfil[perfil]
df_pos["score_perfil"] = sum(scores[dim] * peso for dim, peso in pesos.items())

st.subheader("📊 Resultados para tu escenario")

mejor = df_pos["score_perfil"].idxmax()
col1, col2, col3 = st.columns(3)
col1.metric("🏆 Mejor auto para tu perfil", mejor)
col2.metric("💵 Ganancia mensual", f"${df_pos.loc[mejor, 'ganancia_neta_usd']:,.0f} USD")
col3.metric("⏱️ Payback", f"{df_pos.loc[mejor, 'payback_meses']:.1f} meses")
st.caption(
    f"🔧 Recuperan la inversión a tiempo: **{como_vienen['recupera_a_tiempo'].sum()} de {len(df_res)}** autos como vienen y "
    f"**{con_gnc['recupera_a_tiempo'].sum()} de {len(df_res)}** si a los que no tienen GNC se les instala el equipo (USD {COSTO_EQUIPO_GNC_USD:,})."
)

st.divider()

col_izq, col_der = st.columns(2)

patch_gnc = mpatches.Patch(color="#2ecc71", label="Con GNC")
patch_nafta = mpatches.Patch(color="#3498db", label="Nafta")

with col_izq:
    st.subheader("Ranking por tu perfil (score 0-100)")
    df_plot = df_pos.sort_values("score_perfil", ascending=True)
    colores = ["#2ecc71" if usa_gnc[m] else "#3498db" for m in df_plot.index]

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.barh(df_plot.index, df_plot["score_perfil"], color=colores)
    for i, v in enumerate(df_plot["score_perfil"]):
        ax.text(v + 0.5, i, f"{v:.0f}", va="center", fontsize=8)
    ax.legend(handles=[patch_gnc, patch_nafta])
    ax.set_xlabel("Score (0-100)")
    ax.set_xlim(0, 110)
    st.pyplot(fig)
    plt.close()

with col_der:
    st.subheader("Ganancia neta mensual (USD)")
    df_plot2 = df_pos.sort_values("ganancia_neta_usd", ascending=True)
    colores2 = ["#2ecc71" if usa_gnc[m] else "#3498db" for m in df_plot2.index]

    fig2, ax2 = plt.subplots(figsize=(8, 6))
    ax2.barh(df_plot2.index, df_plot2["ganancia_neta_usd"], color=colores2)
    for i, v in enumerate(df_plot2["ganancia_neta_usd"]):
        ax2.text(v + 2, i, f"${v:,.0f}", va="center", fontsize=8)
    ax2.legend(handles=[patch_gnc, patch_nafta])
    ax2.set_xlabel("USD/mes")
    st.pyplot(fig2)
    plt.close()

st.divider()

st.subheader("🔍 ¿Qué auto representa cada modelo en el análisis?")
st.markdown("""
Los precios de compra son medianas del mercado de **autos usados** en MercadoLibre.
Antes de tomar una decisión, verificá que el auto que vas a comprar se acerque
a estas características — de lo contrario la rentabilidad real va a diferir.
""")

tabla_perfil = pd.DataFrame(
    {
        "Modelo": list(consumo_por_modelo.keys()),
        "Precio mediano (USD)": [precio_mediano[m] for m in consumo_por_modelo],
        "Año típico": [str(año_mediano[m]) for m in consumo_por_modelo],
        "Km típicos": [f"{km_mediano[m]:,.0f} km" for m in consumo_por_modelo],
        "GNC": ["✅" if tiene_gnc[m] else "❌" for m in consumo_por_modelo],
        "Años que le quedan en Cabify": [int(años_habilitacion[m]) for m in consumo_por_modelo],
        "Ganancia/mes (USD)": [
            f"${df_res.loc[m, 'ganancia_neta_usd']:,.0f}" if df_res.loc[m, "ganancia_neta_usd"] > 0 else "❌ Negativa" for m in consumo_por_modelo
        ],
    }
).sort_values("Precio mediano (USD)")
tabla_perfil["Precio mediano (USD)"] = tabla_perfil["Precio mediano (USD)"].map(lambda x: f"${x:,.0f}")

st.dataframe(tabla_perfil, use_container_width=True, hide_index=True)

st.divider()

st.subheader("📋 Tabla comparativa completa")
tabla = (
    df_res[
        [
            "precio_compra_usd",
            "ganancia_neta_usd",
            "payback_meses",
            "años_habilitacion",
            "recupera_a_tiempo",
            "costo_combustible_ars",
            "amortizacion_mensual_ars",
            "mantenimiento_mensual_ars",
            "tiene_gnc",
        ]
    ]
    .sort_values("ganancia_neta_usd", ascending=False)
    .copy()
)

tabla["ganancia_neta_usd"] = tabla["ganancia_neta_usd"].apply(lambda x: f"${x:,.0f}" if x > 0 else f"❌ -${abs(x):,.0f}")
tabla["precio_compra_usd"] = tabla["precio_compra_usd"].map(lambda x: f"${x:,.0f}")
tabla["payback_meses"] = tabla["payback_meses"].apply(lambda x: f"{x:.1f} meses" if math.isfinite(x) else "No se recupera")
for col in ["costo_combustible_ars", "amortizacion_mensual_ars", "mantenimiento_mensual_ars"]:
    tabla[col] = tabla[col].map(lambda x: f"${x:,.0f}")
tabla["recupera_a_tiempo"] = tabla["recupera_a_tiempo"].map({True: "✅", False: "❌"})
tabla.columns = [
    "Precio compra (USD)",
    "Ganancia/mes (USD)",
    "Payback",
    "Años en Cabify",
    "¿Recupera a tiempo?",
    "Combustible (ARS)",
    "Amortización (ARS)",
    "Mantenimiento (ARS)",
    "GNC",
]
tabla["GNC"] = tabla["GNC"].map({True: "✅", False: "❌"})

st.dataframe(tabla, use_container_width=True)

st.divider()
st.caption("Proyecto de Data Science — Franco Cataldi Gagliardi | Datos: MercadoLibre, DolarHoy.com | 2026")
