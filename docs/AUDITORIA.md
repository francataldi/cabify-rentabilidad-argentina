# Revisión del proyecto — diciembre 2026

Revisión completa del pipeline (scraping → limpieza → modelo de costos → Montecarlo →
scoring → Random Forest → dashboard). Separo dos cosas:

1. **Lo que ya cambié en el código** sin mover ningún resultado.
2. **Lo que conviene decidir**, porque sí cambia los rankings. Cada punto trae el
   impacto medido con el modelo actual (tipo de cambio $1.420, mediana por modelo).

---

## 1. Cambios hechos (los números no se mueven)

| Cambio | Por qué |
|---|---|
| `src/modelo.py` tiene ahora `CONSUMO_L_100KM` y `TIENE_GNC`, y `calcular_rentabilidad` acepta arrays | Los diccionarios estaban copiados en 4 lugares (notebooks 03, 04, 05 y dashboard) y la fórmula reescrita en 3. Ahora hay una sola fuente de verdad. |
| Montecarlo (04) y scoring (05) llaman a `calcular_rentabilidad` | Verifiqué que con semilla 42 la simulación da exactamente lo mismo (diferencia máxima 7e-13 USD). |
| `src/tipo_cambio.py` con `get_tipo_cambio()` | Antes había 4 copias del scraping de dolarhoy, y en los notebooks sin manejo de errores: si la página cambiaba, se rompía todo. Ahora cae a un valor de respaldo ($1.420) y avisa. |
| El notebook 02 guarda también `dashboard/precios_autos_procesado.csv` | La copia del dashboard se hacía a mano y estaba desactualizada (le faltaba la columna `tiene_gnc_titulo`). |
| Dashboard: seguro proporcional por defecto | El slider fijaba $180.000 para todos los autos, distinto del modelo del análisis (1,2% del valor con piso). Ahora es igual al análisis y se puede pisar a mano. |
| Dashboard: GNC de respaldo $500 | Coincide con `PARAMETROS` y el README (antes era $540). |
| Dashboard: tabla de perfiles ordenada por número | Se ordenaba el texto "$9,933" como string, así que el orden era alfabético. |
| Dashboard: payback "No se recupera" | Los autos con pérdida mostraban "inf meses". |
| Dashboard: ruta del CSV relativa al archivo | Antes solo funcionaba lanzando `streamlit` desde la raíz del repo. |
| Notebook 04: celda de limitaciones del Montecarlo | Cierra el punto #10 del roadmap. |
| Correcciones de texto | Notebook 02 decía que el Polo se excluyó por "muy pocos registros" (tiene ~240) y se contradecía sobre el Ford Fiesta. |
| `correr_pipeline.bat` | Corre los notebooks 02 → 06 en orden y después los tests. |
| Tests nuevos | Versión con arrays = versión escalar, diccionarios completos, y el tipo de cambio sin red / con valor absurdo. |

---

## 2. Decisiones pendientes (cambian resultados)

### 2.1 Duplicados y anticipos de plan de ahorro

- Hay **92 filas exactamente duplicadas** en el dataset procesado (125 en el crudo).
- **Fiat Cronos:** 161 de 239 avisos son 0 km y **24 tienen año 2027**, varios a
  USD 2.500–4.700. Eso no es el precio de un auto: son anticipos de plan de ahorro.
  Lo mismo, en menor medida, en Onix Plus (93/179 en 0 km) y Peugeot 208 (99/224).
- Además, esos avisos entran al entrenamiento del Random Forest del notebook 06.

**Propuesta (notebook 02):**

```python
df = df.drop_duplicates()
df = df[df["año"] <= 2026]
relativo = df["precio_usd"] / df.groupby("modelo")["precio_usd"].transform("median")
df = df[~((df["km_num"] == 0) & (relativo < 0.5))]
```

**Impacto:** el top 5 no cambia. El Cronos baja de USD 463 a 454 por mes y el
Onix Plus sube de 129 a 145. Es higiene, pero un reclutador que abra el CSV va a
ver los anticipos.

### 2.2 El Fiat Siena gana, pero no se puede usar mucho tiempo

Con la regla del propio proyecto (antigüedad máxima de 10 años), **los 59 Siena son
modelos 2016–2018** (mediana 2016). Comprado hoy, un Siena 2016 queda fuera de
Cabify en 2027: no alcanza a recuperar la inversión (payback de 13 meses).

Si exijo que al auto le queden **al menos 3 años** de habilitación (año ≥ 2019):

| Modelo | Avisos | Ganancia/mes (USD) |
|---|---|---|
| VW Voyage | 2 | 606 |
| VW Gol | 8 | 593 |
| Chevrolet Prisma | 40 | 578 |
| Renault Logan | 112 | 533 |
| Fiat Cronos | 207 | 452 |

El Siena desaparece y Voyage y Gol quedan arriba con muy pocos avisos. La
recomendación honesta pasa a ser **Prisma o Logan**. Propongo filtrar por año ≥ 2019
o, mejor, agregar "años de habilitación restantes" como dimensión del scoring.

### 2.3 El "hallazgo" GNC vs nafta es en parte un supuesto

`TIENE_GNC` es binario por modelo, y solo 5 de 2.440 títulos mencionan GNC. Pero a
cualquiera de estos autos se le puede instalar un equipo. Si a los que no lo traen
les sumo USD 1.200 de equipo y los paso a GNC (usados, año ≥ 2019):

| Modelo | Ganancia hoy | Con equipo GNC |
|---|---|---|
| Ford Ka | 275 | **556** |
| Chevrolet Onix Plus | 212 | 482 |
| Toyota Etios | 143 | 452 |
| Peugeot 208 | 130 | 383 |

El Ford Ka empata con el Logan. Lo que de verdad ordena el ranking es **el precio de
compra**; el GNC es una decisión del conductor, no una propiedad del modelo.
Propuesta: agregar un toggle "instalar GNC (USD 1.200)" en el dashboard y contar
esto en el README como hallazgo.

### 2.4 El score de payback del notebook 05 no discrimina

El Onix Plus tiene P50 de USD 1,2 por mes, así que su payback da 14.745 meses. Como
el min-max se estira hasta ese valor, todos los demás quedan entre 98 y 100 puntos:
la dimensión "payback" no aporta nada al ranking. En el dashboard pasa algo parecido:
el auto con peor payback estira la escala y comprime al resto.

Propuesta: usar **rendimiento mensual = P50 / precio** (que es 1 / payback, pero no
explota) o recortar el payback a, por ejemplo, 120 meses antes de normalizar.

### 2.5 Montecarlo

- Las variables se sortean independientes y el dólar es normal con desvío $150 (ver
  la celda de limitaciones del notebook 04).
- El notebook 04 usa dólar fijo de $1.420 y el 05 usa el del día, así que los P50
  de uno y otro no coinciden. Propuesta: que ambos usen el mismo valor (el del día,
  guardado una vez en el notebook 02).
- Mejora de fondo: sortear nafta, GNC, ingreso y dólar **correlacionados**
  (descomposición de Cholesky) y agregar saltos de devaluación con una probabilidad
  mensual chica.

### 2.6 Random Forest (notebook 06): la depreciación extrapola

La proyección de depreciación a 3 años le pide al modelo autos de `año_mediano − 3`
(por ejemplo 2013), pero el modelo solo vio autos 2016 en adelante. Un Random Forest
no extrapola: devuelve el valor de la hoja más vieja. Por eso sale que los autos
viejos "retienen" valor (Siena 17%). Además, un auto que hoy es 2016 dentro de 3
años no se puede usar en Cabify.

Propuesta: proyectar con kilometraje (sumar ~47.000 km por año de trabajo) en vez
de restar años, o entrenar con todos los años (sin el filtro ≥ 2016) solo para este
modelo. Esto implica reentrenar, así que lo dejo para correr con el `.bat`.

### 2.7 Scraper

- Toma las primeras 240 publicaciones por relevancia de MercadoLibre, no una
  muestra al azar: los avisos destacados (concesionarias, 0 km) están
  sobrerrepresentados.
- No guarda el ID ni la URL del aviso, así que no se pueden deduplicar
  publicaciones repetidas con distinto título. Propuesta: guardar `id` y `url`.

### 2.8 VW Polo

Se excluyó, pero tiene ~240 avisos (161 en 0 km, igual que el Cronos). La exclusión
es razonable por criterio (casi no se usa en apps), pero el README decía que era por
falta de datos. Ya corregí el texto; queda decidir si se suma o no.

---

## 3. Orden sugerido

1. Decidir 2.1 y 2.2 (cambian el mensaje principal del proyecto).
2. Corregir 2.4 (score de payback) y unificar el dólar de 04 y 05.
3. Correr `correr_pipeline.bat` para regenerar todo, incluido el Random Forest.
4. Después, 2.3 (toggle GNC) y 2.6 (depreciación) como mejoras visibles.
