# Informe de análisis: `Paper_Loreto_Baima.tex`

91 párrafos de prosa, 10368 palabras, 18 secciones analizadas. Todas las métricas son indicadores para orientar la revisión, no veredictos: cada hallazgo debe confirmarse leyendo el pasaje.

## 1. Estructura y cohesión (figuras 1 a 5)

**Qué buscar.** Bloques oscuros en la diagonal de las figuras 2 y 3 (secciones cohesionadas), similitud alta entre introducción y conclusiones (el argumento cierra), y una conexión visible entre resultados e introducción (los resultados dialogan con el problema planteado).

| Sección | Palabras | % del texto | Cohesión interna | Citas |
|---|---|---|---|---|
| Resumen | 305 | 3 % | — | 0 |
| 1 | 950 | 9 % | 0.30 | 23 |
| 2 | 4390 | 42 % | 0.14 | 11 |
| 3 | 2054 | 20 % | 0.23 | 0 |
| 4 | 2241 | 22 % | 0.19 | 23 |
| 5 | 428 | 4 % | 0.39 | 0 |


**Atención:** las secciones 2 son extensas y tienen cohesión interna baja respecto de la mediana (0.23); suelen mezclar diseño, justificación y discusión.

- Similitud resumen ↔ conclusiones: **0.62**.
- Similitud resultados ↔ introducción: **0.08**.
- Coherencia local media entre párrafos consecutivos: 0.32. Transiciones más débiles dentro de una misma sección:
  - p21→p22 (sección 2.2, sim = -0.17): «The two identification branches move the flow in the same range, from 200 to 400 L/h, with the same cloud mask…»
  - p44→p45 (sección 2.5, sim = -0.04): «All rules were fixed in the design, before the data they apply to were acquired, and Supplementary Table 0 doc…»
  - p8→p9 (sección 2, sim = -0.02): «The test bench uses water as the heat transfer fluid and consists of four FP3.0E flat-plate collectors connect…»
  - p52→p53 (sección 2.7, sim = 0.05): «The comparison between the branches is only fair if the flow command is the only thing that distinguishes them…»
  - p78→p79 (sección 4, sim = 0.06): «The durations of the protocol are also common to the two branches. The initial discard, the 1000 s horizon and…»

**Red de conceptos** (modularidad Q = 0.31):
- C1: cloud mask, prediction error, non-inferiority margin, smooth branch model, mask b, replicate, extension, difference, fig, level error
- C2: model, flow rate, PRBS, smooth command, branch, FOPDT model, bilinear model, plant, gain, l h
- C3: datum, rule, hypothesis, outcome, test, band
- C4: run, heater, test bench, collector/stage, heater power, campaign
- Conceptos puente (mayor intermediación): cloud mask (0.66), model (0.18), flow rate (0.14), heater (0.09), prediction error (0.06).
- Conceptos periféricos (una sola conexión; revisar si alguno es central para el argumento): input.
- En el resumen pero no en las conclusiones: heater, replicate, collector/stage, extension, cloud.
- Conceptos que desaparecen durante varias secciones y reaparecen: cost.

**Referencias cruzadas:**
- Etiquetas nunca referenciadas: ninguna.
- Referencias a etiquetas inexistentes: ninguna.
- Referencias hacia adelante fuera de la introducción: 2 → tab:claims (definida en 2.5); 2 → tab:claims (definida en 2.5); 2 → tab:s-prereg (definida en S6. Robustness log); 2 → tab:claims (definida en 2.5); 2.2 → tab:s-energy (definida en S6. Robustness log); 2.4 → tab:robustness (definida en S6. Robustness log); 2.5 → fig:c0 (definida en 3.4); 2.5 → fig:c1 (definida en 3.3); 2.5 → fig:nl (definida en 3.1); 2.5 → fig:c3 (definida en 3.2); 2.5 → fig:c1 (definida en 3.3); 2.5 → tab:s-prereg (definida en S6. Robustness log); 2.6 → fig:s-masks (definida en S6. Robustness log); 2.6 → tab:robustness (definida en S6. Robustness log); 3.3 → tab:rmse (definida en 3.4); 4 → tab:s-energy (definida en S6. Robustness log); Data availability → tab:s-prereg (definida en S6. Robustness log); S1. Test bench det → tab:s-k (definida en S6. Robustness log); S1. Test bench det → tab:robustness (definida en S6. Robustness log); S3. Protocol detai → tab:robustness (definida en S6. Robustness log); S5. Extension deta → fig:s-masks (definida en S6. Robustness log); S5. Extension deta → tab:robustness (definida en S6. Robustness log).
- Secciones de resultados/conclusiones sin citas bibliográficas: 3, 5 (la discusión no se contrasta con la literatura).

![](fig01_red_conceptos.png)
![](fig02_similitud_parrafos.png)
![](fig03_similitud_secciones.png)
![](fig04_hilo_conceptos.png)
![](fig05_referencias.png)

## 2. Notación, terminología y siglas (figura 6)

**Qué buscar.** Cada símbolo y cada término deberían escribirse de una sola forma, y todo símbolo usado debería estar en la nomenclatura.

Algunas diferencias pueden ser intencionales (dos símbolos distintos, o un adjetivo compuesto con guion frente al sustantivo sin guion); lo importante es que cada variante sea una decisión y no un descuido.

| Tipo | Variantes |
|---|---|
| Compuesto escrito de varias formas | gray-box (1) / gray box (1) |
| Compuesto escrito de varias formas | normal-operation (2) / normal operation (2) |
| Compuesto escrito de varias formas | smooth-branch (28) / smooth branch (6) |
| Compuesto escrito de varias formas | prbs-branch (16) / prbs branch (3) |
| Compuesto escrito de varias formas | free-simulation (1) / free simulation (1) |
| Compuesto escrito de varias formas | prediction error (7) / prediction-error (1) |


**Símbolos usados que no figuran en la nomenclatura** (índices numéricos normalizados a *i*; revisar, algunos pueden ser auxiliares legítimos):

| Símbolo | Apariciones | Secciones |
|---|---|---|
| `u_{i}` | 3 | 2 |
| `T_{\i}` | 1 | 2 |
| `Q_{\n}` | 1 | 2 |
| `\DeltaT_{a}` | 1 | 2 |
| `t_{0.95,7}` | 1 | 3 |


**Declarados en la nomenclatura pero no encontrados en el texto:** `\Deltat`.


**Siglas** (el resumen se trata como ámbito aparte):

| Sigla | Situación | Nº | Sección |
|---|---|---|---|
| FIT | usada sin definir | 5 | 2 |
| FP3 | usada sin definir | 1 | 2 |
| GUM | definida y casi no usada después | 0 | 2 |
| INV | definida y casi no usada después | 0 | 2 |
| MPC | definida y casi no usada después | 1 | 1 |
| PRBS | usada sin definir | 45 | 1 |
| PT100 | usada sin definir | 1 | 2 |
| RMSE | usada sin definir | 16 | 2 |
| SHA-256 | usada sin definir | 2 | 2 |


![](fig06_notacion.png)

## 3. Limitaciones y trabajo futuro (figura 7)

**Qué buscar.** Que las limitaciones estén concentradas (idealmente en la discusión o en una subsección propia) y que las conclusiones recojan todos los temas, no solo algunos.

5 declaraciones agrupadas en 3 temas; 0 temas no aparecen en las conclusiones.

| Tema (términos clave) | Nº | Secciones | ¿En conclusiones? |
|---|---|---|---|
| mask, isolate, new | 2 | 2, 4 | sí |
| open, remain, smoothly | 2 | 4, 5 | sí |
| bounded, partial, outcome | 1 | 4 | sí |


<details><summary>Oraciones detectadas</summary>

- [2.6 · no evaluado] Both are exploratory and are reported without a decision threshold, because a correlation over eight masks does not isolate the cause.
- [4 · no resuelto] Therefore, the result neither extends those findings to bilinear systems nor contradicts them, and the question remains open.
- [4 · limitación reconocida] A first limitation is that this partial outcome has a bounded scope.
- [4 · no resuelto] In addition, no new mask exceeded 8.4%, so the extension did not reach the condition of mask B. Thus, the bias was confirmed with new data, while the role of the masks could not be established.
- [5 · no resuelto] What remains open, then, is not which model to use, but how smoothly it can be identified.

</details>

![](fig07_limitaciones.png)

## 4. Calibración de afirmaciones (figura 8)

**Qué buscar.** La proporción de aserción suele subir en resultados y conclusiones, lo cual es normal; el problema aparece cuando una sección afirma con fuerza y, a la vez, declara limitaciones que debilitan esa afirmación.

- **Posible tensión en 4**: 3 declaración(es) de limitación junto a afirmaciones fuertes como:
  - (establish) «Both routes agree with the bilinear description established for collector fields with manipulated flow, and with the nonlinear dependence found in other identified thermal processes.»
  - (evident) «In this bench, by contrast, the manipulated flow multiplies the temperature difference, so it was not evident that those findings would carry over.»
  - (confirm) «The measured parity between the two identification runs met its tolerances, as Table 0 shows, but it covers only the conditions that were measured, and no separate test confirms the rest of the premise.»
- **Posible tensión en 5**: 1 declaración(es) de limitación junto a afirmaciones fuertes como:
  - (establish) «Only with that criterion established would it make sense to advance gradually toward larger plants, such as solar towers, and with real sun, where predicting colder than reality would be more delicate near an upper temperature limit.»

![](fig08_calibracion.png)

## 5. Consistencia de cifras (figura 9)

**Qué buscar.** Que cada porcentaje o factor declarado pueda recalcularse desde una tabla o desde las cifras del texto.

| Sección | Declarado | Estado | Recalculado desde | Oración |
|---|---|---|---|---|
| 2.2 | 4× | coincidencia solo numérica | Both successive drops exceed twice their uncertainty, 1.31 against 0.1 (0.63 → 0.14 = 4.5) | The first 900 s, about four times the dominant time constant of the flow-to- channel, abou… |
| 2.3 | 4× | coincidencia solo numérica | Both successive drops exceed twice their uncertainty, 1.31 against 0.1 (0.63 → 0.14 = 4.5) | These dwell times span one to four times the dominant time constant, so that the dynamics … |
| 2.3 | 4× | coincidencia solo numérica | Both successive drops exceed twice their uncertainty, 1.31 against 0.1 (0.63 → 0.14 = 4.5) | Consecutive levels differ by at least 100 L/h, four times the resolution of the flow meter… |
| 2.3 | 0.4× | no reproducida | — | These 90 s, about 0.4 times the dominant time constant, make the signal change often enoug… |
| 2.3 | 21× | no reproducida | — | At each switch, the PRBS moves the flow as fast as the hardware allows, at about 38 L/h pe… |
| 2.3 | 6× | no reproducida | — | The dwell times are random, from 300 to 900 s, for the same reason as in the smooth comman… |
| 2.4 | 5× | respaldada | Both successive drops exceed twice their uncertainty, 1.31 against 0.1 (0.63 → 0.14 = 4.5) | In each run the four heaters were switched off, on and off again together, in plateaus of … |
| 2.4 | 3× | respaldada | The dwell times are random, from 300 to 900 s, for the same reason as  (300 → 900 = 3.0) | Each validation mask was run three times with the same inputs.… |
| 2.5 | 4× | coincidencia solo numérica | Both successive drops exceed twice their uncertainty, 1.31 against 0.1 (0.63 → 0.14 = 4.5) | The horizon of 1000 s is about the dead time of the flow-to- channel, about 62 s, plus fou… |
| 2.5 | 50% | coincidencia solo numérica | The two identification branches move the flow in the same range, from  (200 → 400 = 50.0) | In each mask, must be lower than that of persistence, and FIT 1 must be at least 50%, wher… |
| 2.5 | 3× | coincidencia solo numérica | The dwell times are random, from 300 to 900 s, for the same reason as  (300 → 900 = 3.0) | It is about three times the sensor accuracy and four times the repeatability of measured i… |
| 2.5 | 4× | coincidencia solo numérica | Both successive drops exceed twice their uncertainty, 1.31 against 0.1 (0.63 → 0.14 = 4.5) | It is about three times the sensor accuracy and four times the repeatability of measured i… |
| 2.6 | 95% | respaldada | Both successive drops exceed twice their uncertainty, 1.31 against 0.1 (1.31 → 0.1 = 92.4) | H1x is supported if the one-sided 95% upper bound of the mean of is at most zero, and refu… |
| 2.6 | 95% | respaldada | Both successive drops exceed twice their uncertainty, 1.31 against 0.1 (1.31 → 0.1 = 92.4) | H1x is supported if the one-sided 95% upper bound of the mean of is at most zero, and refu… |
| 3.2 | 3× | coincidencia solo numérica | The dwell times are random, from 300 to 900 s, for the same reason as  (300 → 900 = 3.0) | For, the interval spans 8.7 to 18.5 kJ/K in the smooth branch and 10.9 to 14.2 kJ/K in the… |
| 3.3 | 6× | no reproducida | — | On the validation runs, the PRBS-branch model predicted 1000 s ahead with a mean RMSE of 0… |
| 3.5 | 95% | coincidencia solo numérica | Both successive drops exceed twice their uncertainty, 1.31 against 0.1 (1.31 → 0.1 = 92.4) | A positive value indicates that masks with more time with the four heaters on tend to have… |
| 4 | 0.8× | no reproducida | — | The 90 s interval of the PRBS, by contrast, amounts to about 0.8 times the identified cons… |
| 4 | 3× | coincidencia solo numérica | The dwell times are random, from 300 to 900 s, for the same reason as  (300 → 900 = 3.0) | What the smooth command loses is precision, because those intervals are about three times … |
| 4 | 13% | no reproducida | — | Mask B kept the four heaters on for 13% of the time, against 2% for mask C. With more powe… |
| 4 | 2% | no reproducida | — | Mask B kept the four heaters on for 13% of the time, against 2% for mask C. With more powe… |
| 4 | 63% | coincidencia solo numérica | 2.72 (12 → 19.8 = 65.0) | took 118 to 175 s to cover 63% of its rise, against 54 to 98 s for, and it rose less than.… |
| 4 | 91% | coincidencia solo numérica | Both successive drops exceed twice their uncertainty, 1.31 against 0.1 (1.31 → 0.1 = 92.4) | The measured static gains were 86 to 91% of the lossless values, as Supplementary Table 0 … |


![](fig09_cifras.png)

## 6. Movimientos retóricos de la introducción (figura 10)

**Qué buscar.** La secuencia típica es M1 → M2 → M3: territorio con citas, luego un vacío formulado con nitidez, y finalmente la contribución que responde a ese vacío. Un vacío formulado en varios párrafos separados, o una contribución que no retoma los términos del vacío, debilita la introducción. Esta clasificación es heurística.

- Párrafos con marcas de vacío (M2): [5]. Párrafos con marcas de contribución (M3): [6, 7].

<details><summary>Oraciones M2 (vacío)</summary>

- §5: A gentle command moves the flow rarely and slowly, so it may starve the model of the very information that justifies making it bilinear.

</details>


![](fig10_movimientos.png)

## 7. Posicionamiento frente a la literatura (figura 11)

Comparación del resumen del artículo con 39 referencias (36 con resumen, el resto solo con título; con solo títulos la estimación es gruesa). **Qué buscar:** las referencias más cercanas a tu trabajo deberían aparecer en la discusión, contrastadas con tus resultados.

| Referencia | Similitud | Dónde se cita | Base | Título |
|---|---|---|---|---|
| Sturzenegger2014 | 0.74 | no citada en el texto | resumen | Frequency-domain identification of a ventilated room for model based c |
| Bagle2026 | 0.67 | citada en resultados/discusión/conclusiones | resumen | Adaptive system identification to support model-based controls in buil |
| TCST2025 | 0.61 | citada en resultados/discusión/conclusiones | resumen | Learning-Based Practical Nonlinear Predictive Controller for Solar The |
| NunezReyes2005 | 0.53 | citada solo antes de resultados | resumen | Predictive control of a solar air conditioning plant with simultaneous |
| Brus2010 | 0.48 | citada en resultados/discusión/conclusiones | resumen | Black-box identification of solar collector dynamics with variant time |
| Ampuno2019 | 0.41 | citada en resultados/discusión/conclusiones | resumen | Apparent delay analysis for a flat-plate solar field model designed fo |
| Si2026 | 0.31 | no citada en el texto | resumen | A physically constrained hybrid modeling framework for real-time simul |
| Ampuno2018 | 0.30 | citada en resultados/discusión/conclusiones | resumen | Modeling and simulation of a solar field based on flat-plate collector |
| Zacekova2015 | 0.29 | no citada en el texto | resumen | Identification and energy efficient control for a building: Getting in |
| Roca2008 | 0.29 | citada en resultados/discusión/conclusiones | resumen | Solar field control for desalination plants |
| Mendes2014 | 0.29 | no citada en el texto | resumen | A bilinear FSP-SPC in a solar desalination plant collector field |
| Ljung1999 | 0.26 | citada solo antes de resultados | título | System Identification: Theory for the User |


**Candidatas para contrastar en la discusión:** Sturzenegger2014, NunezReyes2005, Si2026.


![](fig11_posicionamiento.png)
