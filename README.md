# 🚗 Análisis de Rentabilidad de Vehículos para Cabify en Argentina

[![tests](https://github.com/francataldi/cabify-rentabilidad-argentina/actions/workflows/tests.yml/badge.svg)](https://github.com/francataldi/cabify-rentabilidad-argentina/actions/workflows/tests.yml)

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red?logo=streamlit)
![Playwright](https://img.shields.io/badge/Scraping-Playwright-green?logo=playwright)
![Status](https://img.shields.io/badge/Status-Completado-brightgreen)
![Montecarlo](https://img.shields.io/badge/Simulación-Montecarlo-purple)
![ML](https://img.shields.io/badge/ML-Random_Forest-orange?logo=scikitlearn)
![Argentina](https://img.shields.io/badge/Mercado-Argentina-lightblue)
![Licencia](https://img.shields.io/badge/Licencia-MIT-lightgrey)

## 🚀 Dashboard interactivo
**[→ Ver dashboard en vivo](https://cabify-rentabilidad-argentina.streamlit.app)**

Configurá tu escenario (km diarios, precio de nafta, GNC, seguro) y obtené un ranking de rentabilidad personalizado en tiempo real.

---

## 🏆 Hallazgos principales

- **Como vienen, solo cuatro autos recuperan la inversión con margen antes de quedar fuera de Cabify; con un equipo de GNC, doce, nueve de ellos con margen.** Recuperar a tiempo es terminar de pagarse dentro de los 10 años que acepta Cabify y antes de los 300.000 km. Los cuatro son Chevrolet Prisma, VW Gol, Renault Logan y Fiat Cronos, y los cuatro suelen venir con GNC. Si a los otros se les instala el equipo (USD 1.200) se suman Ford Ka, Etios, Versa, Virtus, Onix Plus, Polo, 208 y Yaris. Repitiendo el Montecarlo con 100 semillas distintas, los cuatro llegan siempre y, de los doce, nueve también. Los otros tres quedan en el límite: el Etios llega en 89, el Ka en 32 y el Yaris en 4.
- **El Onix Plus y el Polo sin GNC quedan afuera por kilometraje:** ganan $78 y $61 USD/mes y se pagarían en 78 y 85 meses, dentro de los años que les quedan en Cabify, pero con más de 300.000 km, la vida útil que supone el modelo. En la simulación su ganancia mediana es negativa.
- **El VW Gol y el Chevrolet Prisma son los más robustos:** ganan ~$525 y ~$537 USD/mes con los valores por defecto (en Montecarlo, P10 a P90: $35 a $774 y $39 a $794), cuestan ~$12.250 y ~$10.640 USD y recuperan lo invertido en menos de dos años.
- **El auto que más gana por mes ya no puede trabajar:** el Fiat Siena con GNC gana ~$596 USD/mes con los valores por defecto (en Montecarlo, mediana $505 y rango P10 a P90 de **$106 a $856**) y es el más barato (~$9.210 USD), pero su año mediano es 2016 y Cabify/GCBA exigen antigüedad máxima de 10 años. Al sumar los años de habilitación que le quedan a cada auto, el Siena y el VW Voyage salen del ranking: un auto barato porque es viejo puede no tener tiempo de devolver lo que costó.
- **El GNC pasó de ventaja a condición de viabilidad:** los autos a GNC gastan ~$195.000 ARS/mes en combustible contra $595.000-714.000 de los de nafta. Los 6 primeros puestos son todos GNC; en la simulación de Montecarlo, siete autos a nafta (Onix Plus, Virtus, Polo, Versa, 208, Yaris, Corolla) tienen ganancia mediana **negativa**: pierden plata en el escenario típico. Ojo: el GNC es una decisión del conductor, no del modelo de auto. Qué modelos "suelen venir" con equipo es un supuesto: solo 5 de 2.531 avisos lo dicen en el título. Si el auto no lo trae, hay que sumarle los USD 1.200; en el dashboard se puede simular.
- **El mantenimiento es el costo silencioso:** prorratear cubiertas, frenos y service cuesta $312.000-468.000 ARS/mes según el modelo. Incorporarlo (modelo económico v2, junto con valor residual y seguro/patente proporcionales al valor del auto) bajó la ganancia promedio del análisis ~48%.
- **El ingreso bruto mensual sigue siendo la variable de mayor impacto** en la sensibilidad (±$229 USD ante ±20%), por encima del tipo de cambio (-$135/+$199) y los km diarios (±$82): el conductor controla su rentabilidad más con sus horas de trabajo que con los costos del auto.
- **Modelo ML de precios (Random Forest):** con un split aleatorio predice el precio con R² 0,860 y MAE ~$1.510 USD, apenas mejor que la regresión lineal baseline (R² 0,852, MAE $1.645). Esa cifra es optimista: hay avisos casi idénticos que caen a los dos lados del split. Con **validación cruzada agrupada por modelo y año** (cada combinación entera en train o en test) el Random Forest baja a **R² 0,79 ± 0,08** (MAE $1.806) y la regresión lineal queda mejor (R² 0,82 ± 0,05, MAE $1.726): el bosque sirve para comparar avisos de modelos y años que ya vio, no para tasar una combinación nueva. Año y km explican >75% de la importancia. La depreciación a 3 años/+100.000 km se proyecta con un segundo modelo entrenado con autos de todos los años, para no extrapolar fuera de lo que vio.
- **El Toyota Corolla es el peor negocio del análisis:** su precio de entrada (~$24.000 USD) genera amortización, seguro y patente imposibles de cubrir — opera a pérdida (-$192 USD/mes) y, como es el más caro, es el que más dólares tiene para perder en depreciación.

---

## 📸 Vista del análisis

**Dashboard** — captura del 28/12/2026, con el blue a $1.720; los números cambian con el dólar del día:

![Dashboard](reports/figures/08_dashboard.png)

**Ranking de rentabilidad (modelo v2)** — ganancia neta mensual y payback por modelo; los autos con GNC dominan y dos quedan a pérdida:

![Ranking de rentabilidad](reports/figures/02_ranking_rentabilidad.png)

**Simulación de Montecarlo** — distribución de ganancia mensual en 10.000 escenarios por modelo, con percentiles P10/P50/P90:

![Distribuciones Montecarlo](reports/figures/03_montecarlo_distribuciones.png)

**Modelo ML de predicción de precios** — precio predicho vs real en el test set (Random Forest, R² 0,860 con split aleatorio; 0,79 con validación agrupada):

![Predicho vs real](reports/figures/06_pred_vs_real.png)

---

## 📌 Descripción
Proyecto de Data Science que analiza qué vehículo es más rentable para trabajar
en plataformas de ride-hailing (Cabify) en Argentina, considerando costos de
adquisición, combustible, mantenimiento, depreciación con valor residual,
seguro/patente proporcionales al valor del auto y simulación de escenarios
macroeconómicos. Incluye una capa de Machine Learning que predice precios de
mercado, detecta oportunidades de compra y proyecta depreciación.

El análisis cubre **16 modelos de autos** elegibles para Cabify (año ≥ 2016),
**2.531 publicaciones reales de MercadoLibre** post-limpieza y **10.000
escenarios simulados** por modelo mediante Montecarlo.

---

## 🔍 Metodología

| Fase | Descripción | Herramientas |
|---|---|---|
| 1. Scraping | Recolección de precios de MercadoLibre (3.780 registros) | Playwright, BeautifulSoup |
| 2. Limpieza | Normalización de monedas, duplicados y anticipos de planes de ahorro, outliers con IQR | pandas |
| 3. Filtro regulatorio | Solo autos elegibles para Cabify: año ≥ 2016 (antigüedad máx. 10 años GCBA), y años de habilitación que le quedan a cada auto | pandas |
| 4. EDA | Análisis exploratorio de precios y km por modelo, validación del supuesto GNC | matplotlib, seaborn |
| 5. Modelo de costos v2 | TCO mensual: combustible, amortización con valor residual, mantenimiento por km, seguro y patente proporcionales al valor | Python |
| 6. Montecarlo | 10.000 escenarios por modelo con variables inciertas | NumPy |
| 7. Sensibilidad | Tornado chart de impacto de cada variable | matplotlib |
| 8. Scoring | Ranking multicriterio por perfil de conductor | pandas |
| 9. ML de precios | Random Forest: predicción de precio, detección de oportunidades, depreciación proyectada | scikit-learn |
| 10. Dashboard | App interactiva con parámetros configurables | Streamlit |

---

## 📊 Datos

- **Fuente:** MercadoLibre Argentina — sección autos usados
- **Fecha de los precios:** avisos bajados en mayo de 2026. En julio se rehízo la limpieza, no el scraping
- **Registros:** 3.780 publicaciones scrapeadas → **2.531 elegibles** tras sacar duplicados y anticipos de planes de ahorro, filtro regulatorio (año ≥ 2016) y limpieza de outliers
- **Modelos analizados:** 16. El VW Polo se sumó en diciembre de 2026: la mayoría de sus avisos son 0 km y, sin GNC, deja apenas ~$61 USD/mes
- **Tipo de cambio:** los precios de los avisos en pesos (el 79%) se pasan a dólares a $1.400, el blue de mayo de 2026, cuando se bajaron. Los ingresos y costos de los notebooks usan $1.530, el blue de julio
- **Por qué el dashboard da otros números:** usa los mismos precios en USD, pero calcula ingresos y costos con el blue del día (dolarhoy.com). Si el dólar sube y el ingreso en pesos no, la ganancia en USD baja

---

## 🧮 Supuestos del modelo económico

Los valores por defecto de `src/modelo.py`. En el dashboard se pueden cambiar.

| Variable | Valor | De dónde sale |
|---|---|---|
| Ingreso bruto | $2.000.000 ARS/mes | Relevamiento de iProfesional a más de 25 choferes activos (2025): jornada de 8 h, lunes a sábado |
| Comisión de Cabify | 12,5% | Valor oficial de Cabify Argentina |
| Kilómetros | 150 por día, 26 días por mes | Estimación para 8 h de trabajo en AMBA |
| Nafta súper | $2.034 ARS/litro | Precio de AMBA; el dashboard lo actualiza si puede leerlo |
| GNC | $500 ARS/m³, unos 10 m³ cada 100 km | Precio de AMBA y consumo equivalente aproximado |
| Seguro todo riesgo | 1,2% mensual del valor del auto, con piso de $140.000 | Regla aproximada del mercado asegurador de AMBA |
| Patente | 4,5% anual sobre el valor fiscal, que es ~80% del de mercado | Regla aproximada de AMBA |
| Vida útil | 300.000 km | Kilometraje antes de renovar el auto. Un auto que se termina de pagar después de ese punto no cuenta como recuperado |
| Valor residual | 35% del precio de compra | Lo que conserva un auto con 300.000 km; la amortización solo cubre la pérdida de valor |
| Mantenimiento | $80 a $120 ARS por km según el modelo | Cubiertas, frenos, aceite, service, embrague y distribución; los Peugeot y los turbo tienen repuestos más caros |
| Payback | Precio de compra ÷ (ganancia neta + amortización) | La amortización es desgaste, no un pago: restarla también acá descontaría dos veces el precio del auto |
| Equipo de GNC | USD 1.200, solo para los modelos que no suelen traerlo | Estimación |
| Tipo de cambio | $1.400 ARS/USD para los precios de los avisos; $1.530 para ingresos y costos en los notebooks y el dólar blue del día de dolarhoy.com en el dashboard | Blue de mayo de 2026 (cuando se bajaron los avisos) y de julio (cuando se procesaron). Fijarlo hace que los notebooks den siempre lo mismo |

---

## 📁 Estructura del proyecto

    cabify-rentabilidad-argentina/
    ├── data/raw/
    │   └── precios_autos_raw.csv         # 3.780 publicaciones scrapeadas de MercadoLibre
    ├── notebooks/
    │   ├── 01_scraping.ipynb             # Scraping de MercadoLibre
    │   ├── 02_limpieza_EDA.ipynb         # Limpieza, filtro regulatorio y EDA
    │   ├── 03_modelo_costos.ipynb        # Modelo de rentabilidad v2
    │   ├── 04_montecarlo.ipynb           # Simulación de Montecarlo
    │   ├── 05_scoring.ipynb              # Scoring multicriterio
    │   └── 06_prediccion_precios.ipynb   # ML: predicción de precios y depreciación
    ├── src/
    │   ├── scraper.py                    # Spider de MercadoLibre
    │   ├── modelo.py                     # Modelo económico v2: parámetros, consumos, GNC y fórmula
    │   ├── precios_combustible.py        # Precio de la nafta con valor de respaldo
    │   └── tipo_cambio.py                # Dólar blue de dolarhoy con valor de respaldo
    ├── dashboard/
    │   ├── app.py                        # App Streamlit
    │   ├── precios_autos_procesado.csv   # Dataset limpio que usa el dashboard
    │   └── requirements.txt              # Lo que instala Streamlit Cloud
    ├── tests/                            # Modelo económico, tipo de cambio, scraper y arranque del dashboard
    ├── docs/AUDITORIA.md                 # Revisión de diciembre 2026 y decisiones pendientes
    ├── reports/figures/                  # Gráficos del README
    ├── models/                           # Modelos ML entrenados (no versionados)
    ├── ROADMAP.md                        # Fases del proyecto
    ├── correr_pipeline.bat               # Corre los notebooks 02 a 06 y los tests (Windows)
    ├── pyproject.toml                    # Configuración de pytest y ruff
    └── requirements.txt                  # Entorno completo para los notebooks

---

## 🛠️ Stack tecnológico

- **Lenguaje:** Python 3.11
- **Datos:** pandas · numpy · scipy
- **Scraping:** Playwright · BeautifulSoup · requests
- **Visualización:** matplotlib · seaborn · plotly
- **Modelado:** scikit-learn (Random Forest) · NumPy (Montecarlo)
- **Dashboard:** Streamlit
- **Deploy:** Streamlit Cloud

---

## 🚀 Cómo ejecutar el proyecto localmente

```bash
# 1. Clonar el repo
git clone https://github.com/francataldi/cabify-rentabilidad-argentina.git

# 2. Crear y activar el entorno
conda create -n cabify-ds python=3.11.8
conda activate cabify-ds
pip install -r requirements.txt

# 3. Correr el scraper (opcional — el dataset ya está incluido)
python src/scraper.py

# 4. Abrir los notebooks
jupyter lab

# 5. Correr el dashboard
streamlit run dashboard/app.py

# 6. Correr los tests
pip install pytest
python -m pytest
```

En Windows, `correr_pipeline.bat` ejecuta los notebooks 02 a 06 en orden (incluye
reentrenar el Random Forest) y después corre los tests.

---

## 📄 Licencia

El código se puede usar libremente bajo la [licencia MIT](LICENSE).

---

## 👤 Autor

**Franco Cataldi Gagliardi**

Estudiante de Ciencia de Datos — Universidad de Buenos Aires (UBA)

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Franco_Cataldi-blue?logo=linkedin)](https://www.linkedin.com/in/franco-cataldi-gagliardi-2347a9268/)
[![GitHub](https://img.shields.io/badge/GitHub-francataldi-black?logo=github)](https://github.com/francataldi)
