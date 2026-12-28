# Revisión del proyecto — diciembre 2026

Revisión completa del pipeline (scraping → limpieza → modelo de costos → Montecarlo →
scoring → Random Forest → dashboard). Separo dos cosas:

1. **Lo que cambié en el código** sin mover ningún resultado.
2. **Lo que cambia los rankings.** Cada punto trae el diagnóstico y el impacto que
   medí al principio de la revisión (tipo de cambio $1.420, mediana por modelo), y
   al final de cada uno, qué hice.

---

## 1. Cambios hechos (los números no se mueven)

| Cambio | Por qué |
|---|---|
| `src/modelo.py` tiene ahora `CONSUMO_L_100KM` y `TIENE_GNC`, y `calcular_rentabilidad` acepta arrays | Los diccionarios estaban copiados en 4 lugares (notebooks 03, 04, 05 y dashboard) y la fórmula reescrita en 3. Ahora hay una sola fuente de verdad. |
| Montecarlo (04) y scoring (05) llaman a `calcular_rentabilidad` | Verifiqué que con semilla 42 la simulación da exactamente lo mismo (diferencia máxima 7e-13 USD). |
| `src/tipo_cambio.py` con `get_tipo_cambio()` | Antes había 4 copias del scraping de dolarhoy, y en los notebooks sin manejo de errores: si la página cambiaba, se rompía todo. Ahora cae a un valor de respaldo y avisa. |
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

## 2. Cambios que mueven resultados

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

**Hecho.** El notebook 02 saca 125 duplicados y 24 anticipos (23 Cronos y 1 Polo)
antes del filtro de año. Quedan 2.319 publicaciones elegibles.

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

**Hecho.** `src/modelo.py` calcula los años de habilitación que le quedan a cada
auto (año + 10 − 2026). Los notebooks 03 y 05 y el dashboard marcan si el auto
recupera la inversión antes de quedar afuera, y el ranking solo incluye a los que
sí: **Chevrolet Prisma, VW Gol, Renault Logan y Fiat Cronos**. Los años de
habilitación también son una dimensión del scoring.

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

**Hecho.** El dashboard tiene la opción "Instalarle GNC a todos", que suma USD 1.200
al precio de los autos que no lo traen. El README lo menciona.

### 2.4 El score de payback del notebook 05 no discrimina

El Onix Plus tiene P50 de USD 1,2 por mes, así que su payback da 14.745 meses. Como
el min-max se estira hasta ese valor, todos los demás quedan entre 98 y 100 puntos:
la dimensión "payback" no aporta nada al ranking. En el dashboard pasa algo parecido:
el auto con peor payback estira la escala y comprime al resto.

Propuesta: usar **rendimiento mensual = P50 / precio** (que es 1 / payback, pero no
explota) o recortar el payback a, por ejemplo, 120 meses antes de normalizar.

**Hecho.** El notebook 05 y el dashboard usan el rendimiento (ganancia / precio) en
lugar del payback.

### 2.5 Montecarlo

- Las variables se sortean independientes y el dólar es normal con desvío $150 (ver
  la celda de limitaciones del notebook 04).
- El notebook 04 usa dólar fijo de $1.420 y el 05 usa el del día, así que los P50
  de uno y otro no coinciden. **Hecho:** todos los notebooks usan
  `TIPO_CAMBIO_REFERENCIA` = $1.500, el blue de julio, cuando se procesaron los datos. Así dan
  siempre lo mismo. El dashboard sigue usando el del día.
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

**Hecho en el código, falta correrlo.** El notebook 02 guarda
`precios_autos_todos_los_anios.csv` (sin el filtro de año) y el 06 entrena con eso
un segundo Random Forest solo para la depreciación. También marca qué autos siguen
habilitados dentro de 3 años. Los textos con porcentajes se actualizan después de
correr `correr_pipeline.bat`.

### 2.7 Scraper

- Toma las primeras 240 publicaciones por relevancia de MercadoLibre, no una
  muestra al azar: los avisos destacados (concesionarias, 0 km) están
  sobrerrepresentados.
- No guarda el ID ni la URL del aviso, así que no se pueden deduplicar
  publicaciones repetidas con distinto título. Propuesta: guardar `id` y `url`.
  **Hecho:** el scraper guarda `id_publicacion` y `url`, y el notebook 02 deduplica
  por `id_publicacion` cuando la columna existe (el CSV crudo actual no la tiene).

### 2.8 VW Polo

Se excluyó, pero tiene ~240 avisos (161 en 0 km, igual que el Cronos). La exclusión
es razonable por criterio (casi no se usa en apps), pero el README decía que era por
falta de datos. Ya corregí el texto; queda decidir si se suma o no.

**Hecho (diciembre 2026):** se sumó. Con 215 publicaciones elegibles gana ~$99 USD/mes,
tardaría 177 meses en pagarse y no entra en el ranking. El Random Forest de precios
empeora un poco (R² 0,873 → 0,845) porque sus avisos casi 0 km son muy dispersos.

### 2.9 Fecha del dólar y fecha de los precios

Los avisos se bajaron en mayo de 2026, con el blue en ~$1.420, y se pasaron a dólares
con el de julio ($1.500). El 79% de los avisos está en pesos, así que esos precios en
USD quedan ~6% más bajos que con el dólar de mayo. **Hecho:** el README y el dashboard
lo aclaran.

**Hecho después:** los avisos se pasan a dólares con `TIPO_CAMBIO_AVISOS` = $1.420. Los
precios medianos suben ~5%, el Siena baja de $626 a $616 USD/mes y el grupo que
recupera a tiempo no cambia. Ingresos y costos siguen a $1.500.

### 2.10 El score del dashboard no usaba la misma escala que el notebook 05

El notebook 05 normaliza cada dimensión de 0 a 100 entre los 16 autos y después saca
los que no recuperan a tiempo. El dashboard sacaba primero y normalizaba entre los que
quedaban: el peor de los cuatro recibía 0, y el puntaje cambiaba al destildar el filtro.
Con el dólar a $1.500, el Maximizador daba Prisma en el dashboard y Gol en el notebook.

**Hecho:** el dashboard normaliza entre los 16 y ahora también da Gol. Los puntajes no
son idénticos porque el dashboard no simula: usa la ganancia calculada en vez de la
mediana del Montecarlo, y no tiene resiliencia ni estabilidad. En el Conservador, Gol
y Prisma quedan empatados (71,2), así que el dólar del día puede dar vuelta el orden.

### 2.11 El payback descontaba dos veces el precio del auto

El payback era precio / ganancia neta, y la ganancia neta ya resta la amortización, que es
el mismo precio repartido por km. **Hecho:** ahora es precio / (ganancia neta +
amortización). Si el auto pierde plata sigue siendo infinito.

Con los valores por defecto pasan de 4 a 7 los que recuperan a tiempo: se suman Onix Plus,
Polo y 208. Son frágiles: ganan menos de $100 USD/mes, llegarían con más de 300.000 km y
en el Montecarlo del notebook 05 su ganancia mediana es negativa, así que ahí siguen
siendo 4.

### 2.12 Los dos escenarios de GNC

El 2.3 dejó el GNC como opción del dashboard, pero el resultado principal seguía dándoles
el equipo gratis a cinco modelos y nada a los otros once. **Hecho:** los notebooks 03 y 05,
el dashboard y el README muestran los dos escenarios: como vienen y con el equipo de
USD 1.200 instalado. Con equipo recuperan 12 de 16, también en el Montecarlo. Cobrarles el
equipo a los cinco que suelen traerlo no cambia la lista.

### 2.13 El "dólar blue" era el oficial

`get_tipo_cambio()` tomaba el sexto valor de dolarhoy.com por posición, y ese es el dólar
oficial. Los dos valores fijos ($1.420 y $1.500) también eran del oficial, así que los puntos
anteriores que los llaman "blue" están mal. **Hecho:** la función busca el bloque "Dólar blue"
por nombre, y si no está usa el respaldo en vez de otro dólar. Los fijos pasan a ser el blue
de venta: $1.400 el 9 de mayo (avisos) y $1.530 el 17 de julio (ingresos y costos).

Las ganancias bajan unos USD 20 por mes (Siena de $616 a $596). Como vienen siguen siendo 4
los que recuperan con margen; en la cuenta directa pasan de 7 a 6 porque sale el Peugeot 208.
Con equipo de GNC siguen siendo 12, pero dos quedan en el límite: repitiendo el Montecarlo con
100 semillas, el Ford Ka llega a tiempo en 32 y el Etios en 89. Antes llegaban siempre.

### 2.14 Recuperar a tiempo también depende de los km

"Recupera a tiempo" miraba solo los años de habilitación, y el README aclaraba a mano que
algunos autos llegarían con más de 300.000 km, la vida útil del modelo. **Hecho:**
`recupera_a_tiempo()` en `src/modelo.py` exige las dos cosas, y la usan los notebooks 03 y 05
y el dashboard. Como vienen, la cuenta directa pasa de 6 a 4 (salen Onix Plus y Polo) y
coincide con la simulación. Con equipo de GNC la cuenta directa sigue en 12, pero la
simulación del notebook 05 baja a 11: el Yaris se pagaría con unos 304.000 km. Con 100
semillas, nueve llegan siempre, el Etios en 89, el Ka en 32 y el Yaris en 4.

---

## 3. Qué falta

1. Correr `correr_pipeline.bat` para regenerar los notebooks, incluido el Random
   Forest del 06, y actualizar los textos del 06 con las métricas nuevas.
2. ~~Decidir si se suma el VW Polo (2.8).~~ Hecho.
3. Montecarlo con variables correlacionadas y saltos de devaluación (2.5).
4. Volver a scrapear con el scraper nuevo para tener `id_publicacion` y `url`.
