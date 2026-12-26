# 🗺️ Roadmap de mejoras — cabify-rentabilidad-argentina

Estado actual del proyecto y lista priorizada de mejoras identificadas a partir
de tres reviews técnicas independientes (mayo 2026). Última actualización: diciembre 2026.

---

## 🔴 Crítico — afecta validez del análisis

| # | Mejora | Tiempo estimado | Estado |
|---|---|---|---|
| 1 | Filtro año ≥ 2016 (regulaciones Cabify GCBA) | 30 min | ✅ Completado |
| 2 | Valor residual en amortización (precio_compra - valor_reventa) | 2hs | ✅ Completado |
| 3 | GNC validado desde títulos del scraping | 1h | ✅ Completado |

## 🟡 Importante — mejora credibilidad del modelo

| # | Mejora | Tiempo estimado | Estado |
|---|---|---|---|
| 4 | Costos de mantenimiento por km | 3hs | ✅ Completado |
| 5 | Seguro y patente diferenciados por modelo | 2hs | ✅ Completado |
| 6 | Documentar fuentes del consumo de combustible | 1h | ✅ Completado |
| 7 | Consumo GNC diferenciado por modelo | 1h | ⏳ Pendiente |

## 🟣 Alto impacto — capa de Machine Learning

| # | Mejora | Tiempo estimado | Estado |
|---|---|---|---|
| 8 | Modelo de predicción de precio (Random Forest/XGBoost) | 4hs | ✅ Completado |
| 9 | Predicción de depreciación a 3 años | 3hs | ✅ Completado |
| 10 | Documentar limitación distribuciones Montecarlo (Log-Normal) | 1h | ✅ Completado (celda nueva en el notebook 04) |

## 🟢 Rápido — higiene del proyecto

| # | Mejora | Tiempo estimado | Estado |
|---|---|---|---|
| 11 | Sacar __pycache__ del repo | 10 min | ✅ Completado |
| 12 | Eliminar CSVs intermedios de data/processed/ | 10 min | ✅ Completado |
| 13 | Consistencia scoring notebook 05 vs dashboard | 1h | ✅ Completado: misma fórmula, diccionarios, seguro, filtro de habilitación y dimensiones de rendimiento y habilitación (el dashboard no tiene P10, así que no usa resiliencia ni estabilidad). Desde diciembre también la misma escala: normaliza entre los 16 autos antes de filtrar |
| 14 | Screenshots del dashboard en el README | 20 min | ✅ Completado |
| 15 | Actualizar fechas y estructura en README | 10 min | ✅ Completado |
| 16 | GitHub Actions para automatizar scraping | 5hs | ⏳ Pendiente |

## 🔵 Revisión de diciembre 2026

Detalle y números en [`docs/AUDITORIA.md`](docs/AUDITORIA.md).

| # | Mejora | Tiempo estimado | Estado |
|---|---|---|---|
| 17 | Una sola fuente de verdad: diccionarios, fórmula y tipo de cambio en `src/` | 2hs | ✅ Completado |
| 18 | Quitar duplicados y anticipos de plan de ahorro (año 2027, 0 km baratos) | 1h | ✅ Completado |
| 19 | Considerar los años de habilitación que le quedan a cada auto | 2hs | ✅ Completado |
| 20 | Toggle "instalar GNC" en el dashboard | 1h | ✅ Completado |
| 21 | Score de payback que discrimine (rendimiento mensual o payback recortado) | 1h | ✅ Completado (rendimiento mensual) |
| 22 | Montecarlo con variables correlacionadas y saltos de devaluación | 4hs | ⏳ Pendiente |
| 23 | Depreciación del Random Forest sin extrapolar fuera del rango de años | 3hs | 🔶 Código listo; falta correr el notebook 06 y actualizar sus textos |
| 24 | Guardar ID y URL del aviso en el scraper | 1h | ✅ Completado (falta volver a scrapear para tenerlos en el CSV) |
| 25 | Payback sin descontar dos veces el precio del auto | 1h | ✅ Completado |
| 26 | Resultado principal con los dos escenarios de GNC | 1h | ✅ Completado |
| 27 | Precios de los avisos con el dólar del mes en que se bajaron | 1h | ✅ Completado |

---

> A medida que se completan las mejoras, cambiar ⏳ Pendiente por ✅ Completado.
