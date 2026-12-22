# P8 — Tabla de trazabilidad por párrafo (Estudio 1 y extensión)

Manuscrito: `manuscrito/Paper_Loreto_Baima.tex`. Metodología: P8, «Registro mínimo» (párrafo → C# → ancla → estatus). Sirve para verificar R1, R2, R6, R7 y R12 y para la auditoría de P9.

**Estado: regenerada el 2026-12-16; §2 renumerada el 2026-12-17 (sin «Overview»); figuras desde la 3 y Eq. (3) renumeradas el mismo día por la nueva Fig. 3 y la ecuación del FOPDT** sobre el texto compilado tras la reestructuración del 10-12, con la numeración actual de secciones, figuras y tablas, tomada del `.aux`. La campaña de la extensión terminó y su evaluación única ya se corrió (V5x cumple, H1x no concluyente, A1x sostenido; bitácora del 16-12). §3.5 tiene un borrador de Claude con solo hechos, y la Introducción, Métodos, Resultados y Discusión se revisaron completas el 16-12 con los hechos de la extensión. I7 se eliminó de la Discusión (decisión del autor) y queda solo en «Other limits». Faltan Resumen, highlights, Conclusiones y §2.8, que redacta el autor. Elaborada por Claude a partir del texto. Los estatus de las interpretaciones (I1–I7) son los que decidió el autor.

Estatus: **conf.** = confirmatorio; **expl.** = exploratorio; **ctx** = contexto con R#; **hip.** = hipótesis no probada; **met.** = descripción del método o del protocolo (sin claim); **desc.** = descripción de datos sin interpretación; **lím.** = límite (medido o declarado) o premisa.

Correspondencia de etiquetas (texto ↔ P2/P3): H1 = C0; A1 = C1; A2 = C2; A3 = C7; E1 = C3; E2 = C4; V5 = E4 de P3. Extensión (P5-X): H1x, A1x, V5x, E3x (prueba I5), E4x (prueba I4).

Numeración actual: Fig. 1 metodología, Fig. 2 banco, Fig. 3 estimación, Fig. 4 señales, Fig. 5 no linealidad (A3), Fig. 6 capacidades (E1), Fig. 7 referencia y A1, Fig. 8 H1, Fig. 9 series, Fig. 10 extensión (H1x, A1x), Fig. 11 E3x. Tabla 1 claims, Tabla 2 robustez, Tabla 3 paridad, Tablas 4–5 parámetros, Tabla 6 RMSE_H (con bloque de la extensión). Suplementario: S1 chequeo K diario, S2 offsets y balance, S3 pre-especificación; Fig. S1 máscaras D–L.

## 1. Introducción

| Párrafo | C# | Ancla / R# | Estatus | Nota |
| --- | --- | --- | --- | --- |
| §1 ¶1 | — | Camacho 2024 | ctx | Problema: nubes, temperatura de salida, el caudal como palanca, MPC y su dependencia del modelo (reescrita 16-12) |
| §1 ¶2 | X2 | Roca 2008, Ampuño 2018/2019, Brus 2010; Medinelli 2007, Chook 2007 | ctx | Por qué el modelo es bilineal, explicado en términos físicos |
| §1 ¶3 | — | Ljung 1999; Rivera 2003, Camacho 2024, Núñez-Reyes 2005; Grote-Ramm 2024, Soto 2026 | ctx | Qué es identificar, la PRBS y su costo, concentrado en un solo lugar. **[REVISAR: posible exageración]** marcada en el .tex |
| §1 ¶4 | X1 | Rivera 2003, Braun 2002, Rivera 2009; Leconte 2012; Bagle 2026, Larsson 2015 | ctx | Diseño amigable con la planta y evidencia previa, lineal en la entrada |
| §1 ¶5 | X1, X4 | Kiss 2024, Heinz 2017 | ctx | Tensión explícita y **enunciado de novedad** («To our knowledge»), con los mismos R# que P1 (R3 de P8). **[REVISAR]** marcada |
| §1 ¶6 | H1, H1x | — | ctx | Aporte (comparación pre-especificada, extensión con ocho nubes, costo en grados) y qué está en juego. **[REVISAR]** marcada; compromete a la Discusión a nombrar el costo (§4 ¶5 lo hace) |
| §1 ¶7 | — | — | met. | Estructura del documento |

## 2. Métodos

| Párrafo | C# | Ancla / R# | Estatus | Nota |
| --- | --- | --- | --- | --- |
| §2 apertura | todos | **Fig. 1** (metodología) | met. | Nueve pasos; (8) y (9) = extensión, con fechas 14–16 Dec y 16 Dec (16-12); recuadro gris con la secuencia de cada corrida (17-12) |
| §2.1 ¶1 | S4, X5 | **Fig. 2** (esquema del banco) | met. | Colectores, tuberías, agua contenida y calefactores aguas arriba; parafraseado del artículo anterior del autor (no publicado, sin cita) |
| §2.1 ¶2 | S1 | Eq. (1) | met. | Calefactores con relé (señal binaria); potencia ideal frente a real (regulador fijo, caída por tensión de red `[AUTOR, 2026-12-17]`), por eso se mide; Ec. (1) y transmisor |
| §2.1 ¶3 | S1, L5 | Tabla S1 | met. + lím. | Calibración, K diaria (Tabla S1 incluye K r12–r14) y medidores no certificados: error de escala constante no favorece a ningún modelo |
| §2.1 ¶4 | — | Tabla 2 | met. | Recableado de la v1.10 |
| §2.1 ¶5–6 | S4, X5 | — | met. | Circuito abierto, adquisición y sensores; parafraseado del artículo anterior del autor |
| §2.2 ¶1 | S4 | Eq. (2); Roca 2008, Ampuño 2018/2019, Camacho 2024 | met. + ctx | Modelo bilineal, símbolos y parámetros; g_i explicada (17-12) |
| §2.2 ¶2 | S4 | Eq. (2); Tabla S2 | met. | Retardo único θ en las entradas (contrastado con `estimar_modelos.py`) y offsets b_i |
| §2.2 ¶3 | — | **Fig. 3** (diagrama de la estimación); Eq. (2) | met. | Simulación libre explicada paso a paso, error y descarte de 900 s; constante de tiempo dominante (233 s, un escalón de caudal previo, verificado en el historial del artículo del banco `[AUTOR, 2026-12-17]`) definida en su primer uso; Fig. 3 citada al inicio (17-12, contrastado con `estimar_modelos.py`) |
| §2.2 ¶4 | — | Fig. 3 | met. | Búsqueda: grilla completa de θ, mínimos cuadrados no lineales, 10 inicios al azar con semilla fija, 910 ajustes |
| §2.2 ¶5 | — | — | met. | Cotas (cero de h_i como mínimo físico), interpolación, Euler implícito y nombres en las figuras |
| §2.2 ¶6 | E1 | Künsch 1989 | met. | Bootstrap por bloques: qué es y por qué bloques (17-12) |
| §2.2 ¶7 | E1 | — | met. + lím. | Bloques, reposición, 200 registros, semilla; θ fijo por costo `[AUTOR, 2026-12-17]`, los intervalos no incluyen la incertidumbre del retardo |
| §2.2 ¶8 | A1 | Smith y Corripio 2006, Ljung 1999; Eq. (3) | met. | Por qué este rival (P2, C1), FOPDT con su ecuación y variables de desviación explicadas (17-12) |
| §2.2 ¶9 | A1 | — | met. | Estimación del FOPDT: diferencias con el criterio del bilineal, cotas, búsqueda por coordenadas (contrastado con `estimar_modelos.py`, P9–P10) |
| §2.2 ¶10 | A1 | — | met. + lím. | Sin T0 ni T_amb en el FOPDT: no manipulables y casi constantes `[AUTOR, 2026-12-17]` (variación medida en IP), y razón de P5 §5.0; sin b_i; el bilineal usa dos entradas medidas más (trabajo futuro) |
| §2.2 ¶11 | — | §3.2 | met. | Congelación del 3-12 y por qué congelar antes de la validación (17-12) |
| §2.3 ¶1 | A2 | Fig. 4; Rivera 2003 | met. | Comando suave: niveles, permanencias, límite de 2 L/(h·s) del controlador de temperatura `[AUTOR, 2026-12-17]` y saltos de 100 L/h, cada uno con su razón |
| §2.3 ¶2 | A2 | Braun 2002, Rivera 2009 | met. | PRBS sin jerga, reloj de 90 s y contraste de velocidad, unas veinte veces (17-12) |
| §2.3 ¶3 | — | Fig. 4d–f | met. | Máscaras con sus razones (binaria, conmutación por separado `[AUTOR, 2026-12-17]`, seis transiciones, misma A, dos de validación) |
| §2.3 ¶4 | — | Fig. 4c | met. | Comando de validación: secuencia del controlador de temperatura `[AUTOR, 2026-12-17]`, reproducida en lazo abierto, y por qué |
| §2.4 ¶1 | — | — | met. | Corridas de la campaña en orden; chequeo diario al inicio de cada día |
| §2.4 ¶2 | A3 | — | met. | Corridas a caudal fijo: para qué sirven (sin la etiqueta A3), orden sorteado y mesetas de 1200 s, con razones `[AUTOR, 2026-12-17]` |
| §2.4 ¶3 | — | — | met. | Mismo día para las identificaciones, orden sorteado `[AUTOR, 2026-12-17]` y orden alternado de la validación |
| §2.4 ¶4 | — | — | met. | Para qué sirven las réplicas y cuándo bastan tres (0.5 °C, remite a §2.5) |
| §2.4 ¶5 | — | — | met. | Piloto: por qué mide la repetibilidad de T4, √2 explicado, regla de 0.25 °C y resultado 0.12 °C; falla de la piloto omitida por decisión del autor (17-12) |
| §2.4 ¶6 | — | Fig. 1 | met. | Remite al recuadro gris de la Fig. 1. Reposo: para qué sirve, pendiente explicada con palabras, umbral de 0.05 °C/min y tasa mediana (17-12) |
| §2.4 ¶7 + lista | — | V1–V4 | met. | Compuertas: 48 °C como corte de §2.1, tolerancias de V3 dichas con palabras, razones de las exclusiones de V4 (17-12) |
| §2.4 ¶8 | — | — | met. | Límites de V1 y V4 por juicio; ninguna corrida válida cerca; pérdidas de VG y VI (≈ 0.1 y 0.2 %) incluidas (16-12) |
| §2.4 ¶9 | — | Tabla 2 | met. | Un solo reintento; corte externo anotado sin consumirlo, por qué (datos descartados sin métricas) y tope de tres (P5 §7); desviaciones 5 y 6 dichas como excepciones decididas, sin números (17-12) |
| §2.5 ¶1 | — | **Tabla 1** (claims) | met. | Qué es una afirmación; confirmatoria frente a exploratoria (17-12) |
| §2.5 ¶2 | H1, A1–A3, E1–E2 | Tabla 1 | met. | Cada afirmación dicha con palabras; la extensión remite a §2.6 (17-12) |
| §2.5 ¶3 | E1, E2 | — | met. | Qué es predecir a 1000 s y RMSE_H; H = 62 s + 4 × 233 s, estimados con el escalón de caudal previo (artículo del banco, versión del 4-11) (17-12) |
| §2.5 ¶4 | — | Eq. (3) | met. | Cómo predice cada modelo; anclaje del FOPDT explicado; persistencia como referencia (17-12); persistencia definida como mantener constante T4 y qué mide su error (17-12) |
| §2.5 ¶5 | — | — | met. | 455 pasos, 1864 instantes, promedio sobre réplicas |
| §2.5 ¶6 | V5 | — | met. | Por qué hace falta V5 (referencia buena; margen generoso con una referencia mala, P0) y diferencia con V1–V4 (17-12) |
| §2.5 ¶7 | V5 | Fig. 1 | met. | R_p definido; persistencia; FIT_H ≥ 50 % fijado por criterio `[AUTOR, 2026-12-17]`; consecuencia de una falla |
| §2.5 ¶8 | H1 | Eq. (4); GUM 2008 | met. | u_comb explicado: para qué, √3, u_T, R_s, ē_s y ē_p (17-12) |
| §2.5 ¶9 | H1 | — | met. | No inferioridad y margen justificado |
| §2.5 ¶10 | H1 | — | met. + lím. | Regla por máscara dicha con palabras; σ_d ≤ m/2. Cobertura k = 1 frente a k = 2 de A3 `[AUTOR, 2026-12-17]`, llevada a §4 ¶6 el 18-12 |
| §2.5 ¶11 | H1 | — | met. | Combinación de máscaras fijada antes |
| §2.5 ¶12 | A1 | — | met. | Regla de A1 dicha con palabras |
| §2.5 ¶13 | A3 | — | met. | Ganancia estática explicada, umbral de 1.5 y su robustez (P5 `[AUTOR, 2026-11-30]`), k = 2 |
| §2.5 ¶14 | E1, E2 | — | met. | Por qué E1; regla de E2 con tercios del rango y su razón (P0) `[AUTOR, 2026-12-17]` |
| §2.5 ¶15 | H1, A1, V5 | Tabla S3 | met. | Reglas fijadas antes; huella SHA-256 explicada, atada a la decisión del paquete de datos (17-12) |
| §2.6 ¶1 | H1x | — | met. | Resultado dividido de B y C dicho en una línea, por qué dos máscaras no bastan, diseño conociendo el resultado y congelación del 10-12, qué cambia en la regla (17-12) |
| §2.6 ¶2 | — | Fig. S1 | met. | Máscaras D–J y L, una corrida cada una (por qué), orden sorteado y ventana de 14 días por el desarme del banco (P5-X `[AUTOR, 2026-12-10]`) |
| §2.6 ¶3 | — | Tabla 2 | met. | Campaña del 14 al 16-12, cableado de validación; desviación 6 explicada; reintento de lecturas sin cambiar la medición `[AUTOR, 2026-12-17]` |
| §2.6 ¶4 | H1x, A1x, V5x | Tabla 1 | met. | e_k explicado, cota unilateral y factor de Student con su porqué, consecuencia de V5x (P5-X §5) (17-12) |
| §2.6 ¶5 | E3x, E4x | — | met. | E3x y E4x dichas con palabras; Spearman explicado; sin umbral y por qué |
| §2.6 ¶6 | H1x | — | met. | B y C fuera (motivaron la pregunta) y sensibilidad; regla de n ≥ 5 y su porqué; huella atada al paquete de datos |
| §2.7 ¶1 | — | Tabla 2 | met. | Para qué el registro; nueve INV o no cumple, por causa; disparos remitidos a §2.1 (17-12) |
| §2.7 ¶2 | — | Tabla 2 | met. | Seis desviaciones; ventana de 07:30 a 18:00 y su razón (P5 `[AUTOR, 2026-12-01]`); pilotos fuera de la tabla |
| §2.7 ¶3 | PA1–PA6 | Tabla 3 | met. | Para qué la paridad; condiciones de las identificaciones y valores medidos (17-12) |
| §2.7 ¶4 | V3 | — | met. | Origen de las tolerancias de 3 y 1 °C |
| §2.7 ¶5 | V3 | — | met. | Tolerancia de 5 °C en validación y su razón `[AUTOR, 2026-12-17]`; límite de 1 % en muestras y su razón |
| §2.8 | — | — | **omitida** `[AUTOR, 2026-12-17]` | Sin sección propia. Lo que debía decir está en §2.5 (estatus, programas probados solo con identificación), §2.6 (extensión diseñada conociendo el resultado), §2.7 y Tabla 2 (desviaciones; la 4 completada: tras probar el código con IS e IP) y Tabla S3 (fechas). No se declara la ausencia de registro externo: «pre-specified» no lo promete |

### Recorte de Métodos (18-12)

A pedido del autor, el cuerpo bajó de unas 12 750 a unas 10 190 palabras en inglés, con una meta flexible de 9 000 a 10 500. Solo se tocó Métodos. El detalle pasó a las Secciones Suplementarias S1 a S6, sin reescribirlo, y en el cuerpo quedó un resumen con qué se hizo, por qué y la remisión a la sección. Reparto: S1 banco (§2.1), S2 estimación (§2.2), S3 protocolo (§2.4), S4 índice, V5, u_comb y A3 (§2.5), S5 extensión (§2.6), S6 robustez y paridad (§2.7). El registro de robustez pasó a ser la Tabla S1. Se mantienen en el cuerpo todos los elementos que usan Resultados y Discusión: los 233 s, la persistencia, la regla de H1, la regla de H1x, la limitación del FOPDT con T0 y T_amb, y el retardo fijo en el bootstrap. Se corrigió d_{1,j} → d_{1,r} en la regla de A1. La numeración de párrafos de §2 en esta tabla corresponde a la versión anterior al recorte.

## 3. Resultados

| Párrafo | C# | Ancla / R# | Estatus | Nota |
| --- | --- | --- | --- | --- |
| §3 apertura | todos | — | met. | Orden de Resultados y por qué; cada regla aplicada una vez (17-12) |
| §3.1 ¶1 | A3 | **Fig. 5** (ancla principal) | conf., sostenido | G, cociente e intervalo frente a 1.5; ganancia definida con palabras, dos condiciones de la regla explícitas (17-12) |
| §3.1 ¶2 | A2 | **Fig. 4b** (ancla principal) | conf., se cumple | Tasa, saltos y rango sobre el archivo de comando; V1 confirma el comando aplicado y cierre explícito (17-12) |
| §3.2 ¶1 | — | Tablas 4–5 | desc. | Parámetros de los tres modelos congelados; escala de C_i y signo de la ganancia de caudal explicados (17-12) |
| §3.2 ¶2 | E1 | **Fig. 6** (ancla principal); Tabla 4 | expl., sostenido | Solapamiento y ancho de los intervalos; sin repetición, cierre como regla, anchura de intervalos cuantificada (17-12). Llevado a la Discusión (I3) el 18-12: intervalos sin θ y anchura |
| §3.3 ¶1 | V5 | **Fig. 7a** (ancla principal); Tabla 6 | conf., cumple | R_p frente a persistencia y FIT_H; razón con la persistencia, persistencia recordada, FIT de C explicado por s(T4), cierre con las dos condiciones (17-12) |
| §3.3 ¶2 | A1 | **Fig. 7b** (ancla principal) | conf., sostenido | d̄₁ ± u_comb; FOPDT como rival razonable frente a la persistencia, signo explicado, cierre que responde a §2.2 ¶8 (17-12) |
| §3.4 ¶1 | H1 | Fig. 8a; Tabla 6 | desc. | Definición de no inferioridad, RMSE_H por rama, M y σ_d; por qué el piso absoluto fija el margen, M por máscara, condición σ_d ≤ m/2 cerrada (17-12) |
| §3.4 ¶2 | H1, L3 | **Fig. 8b** (ancla principal) | conf., **PAR**; L3 | Veredicto por máscara y combinado (R6); zona sombreada de la Fig. 8b, B a 0.02 °C del margen, PAR dicho con palabras (17-12) |
| §3.4 ¶3 | H1 | Tabla 6 | desc. | Errores medios, sin explicarlos (R2); definición primero, signo en las seis réplicas y proporción del RMSE_H (descriptivo, R2) (17-12) |
| §3.4 ¶4 | H1, A1 | Fig. 9 (series; ancla secundaria) | desc. | Hechos de la figura con RMSE_H de las réplicas mostradas; réplica representativa nombrada, propósito de la figura, RMSE_H de los tres modelos (17-12) |
| §3.4 ¶5 | E2 | valor en texto (0 instantes en 200–267 L/h) | expl., no evaluable | —; apertura suavizada, tercios recordados, promedio sobre 1000 s (17-12); cierre cambiado a «los resultados se limitan a caudales medios de 267 a 400 L/h», como alcance y no como pregunta abierta `[AUTOR, 2026-12-18]` |
| §3.5 ¶1 | V5x | Tabla 6 | conf., cumple | R_p frente a persistencia y FIT_H sobre D–L; regla de n completa, comparación con B y C y con la persistencia, V5x recordada y cierre paralelo a V5 (17-12) |
| §3.5 ¶2 | A1x | **Fig. 10a** (ancla principal) | conf., sostenido | d1,k negativo en las 8 máscaras; media y límites; escala frente al bilineal, signo explicado, cierre con significado; Fig. 10 con zonas sombreadas (17-12) |
| §3.5 ¶3 | H1x | **Fig. 10b**; Tabla 6 | desc. | m_k = 0.5 °C, d_k y e_k por máscara; signos con palabras, máscaras cerca del borde y H lejos, consecuencia para H1x (descriptivo, valores de extension.json) (17-12) |
| §3.5 ¶4 | H1x | **Fig. 10b** (ancla principal) | conf., **no concluyente** | ē, u_comb, límites; sensibilidad con B y C (R6); exceso medio interpretado, cierre único con la Fig. 10b, qué significa no concluyente (17-12) |
| §3.5 ¶5 | E3x | **Fig. 11** (ancla principal; el autor puede pasarla al suplementario) | expl. | ρ e intervalo, sin explicarlo (R2); apertura suavizada, E3x dicha con palabras, consecuencia del intervalo sin afirmar tendencia (17-12) |
| §3.5 ¶6 | E4x | Tabla 6 | expl. | Error medio del modelo suave y del PRBS, sin explicarlo (R2); apertura suave, intervalo sin cero, igual que B y C, F e I con el error más negativo (descriptivo, `[AUTOR, 2026-12-17]` la deja en Resultados) |

Verificación de R2 (escaneo del 2026-12-16): ningún párrafo de §3.1–§3.4 usa lenguaje causal ni de mecanismo; las apariciones de «therefore» y «since» aplican una regla de decisión.

## 4. Discusión y limitaciones

Reorganizada el 18-12 a pedido del autor: las limitaciones dejaron de ser una sección aparte y quedaron integradas en la Discusión, junto al resultado que cada una acota, señaladas en la prosa («Una primera limitación…», «Otra limitación…», «El principal límite…») y sin notas al pie ni cursivas. Título «Discussion and limitations». Las referencias a `sec:limitations` en §2.1 y §3.4 ahora apuntan a `sec:discussion`. Conclusiones (§5) contiene, a pedido del autor, el antiguo §4 ¶1 como material para redactarlas (P8 R13).

| Párrafo | C# / L# | Ancla / R# | Estatus | Nota |
| --- | --- | --- | --- | --- |
| §4 ¶1 (I1) | A3, A1 | — | conf. | Abre con el aviso de que las limitaciones se discuten junto a cada hallazgo. Forma bilineal respaldada por dos vías sin cifras (la versión con cifras pasó a Conclusiones); la de la ganancia es la más directa y la del FOPDT tiene la salvedad de las dos entradas `[AUTOR, 2026-12-18]` |
| §4 ¶2 (I1) | A3, A1; H1 | Roca 2008, Ampuño 2018/2019; Medinelli 2007, Chook 2007 | ctx | «Ambas vías…»; H1 dicha con palabras, probada frente a una referencia exigente |
| §4 ¶3 (expectativa) | H1 | P0 (predicción del autor) | ctx | Predicción registrada del autor (sí, confianza baja) y su duda por la no linealidad `[AUTOR, 2026-12-18]` |
| §4 ¶4 (I2) | H1; X1 | Bagle 2026, Larsson 2015 | ctx | Estudios previos lineales en la entrada; cierre «la pregunta queda abierta» `[AUTOR, 2026-12-18]` |
| §4 ¶5 | L3 | — | lím. (**medido**) | «Una primera limitación»: alcance del desenlace parcial (C vale para C; ni B ni la extensión definen un tipo de nubes); la dispersión entre máscaras impidió decidir en la extensión |
| §4 ¶6 | L3; H1, H1x | — | lím. + desc. | Banda de decisión: tres desenlaces dichos con palabras; H1 con banda ≈ 68 % frente a ≈ 95 % de A3 y de la extensión, fijada antes de los datos (sin «sin una razón», a pedido del autor). Aritmética posterior sobre cifras publicadas: con 95 %, H1 sin decidir en B y C; con 68 %, la extensión no sería peor (cota −0.030 °C). Ninguna banda muestra que el modelo suave sea peor. No cambia desenlaces oficiales `[AUTOR, 2026-12-18]` |
| §4 ¶7 | S5 | Tabla 3 | lím. (premisa sin respaldo) | «Otra limitación»: la paridad solo cubre lo medido; las dos diferencias (reposo y cableado, 5.1 → 6.0 kW, más de lo visto al identificar) separan etapas y no ramas, así que no favorecen a ninguna `[AUTOR, 2026-12-18]` |
| §4 ¶8 | — | — | lím. | Duraciones comunes a las ramas: 233 s (un escalón, dominado por la etapa 1) frente a 107 s del FOPDT; duraciones del lado seguro; reloj PRBS ≈ 0.8 τ y no 0.4, sin impedir que su modelo fuera el mejor `[AUTOR, 2026-12-18]` |
| §4 ¶9 (costo) | H1x; L2 | Tabla 3; §3.5 | desc. + interp. + lím. | Costo 0.37 °C, escala, no parejo, intercambio (cierre `[AUTOR, 2026-12-18]`); al final la corrida única (L2): no se midió la variabilidad entre corridas de identificación. Comparación suave frente a FOPDT: lectura de la tabla, no pre-especificada |
| §4 ¶10 (I3) | E1 | Fig. 6; Tabla S; Kiss 2024, Heinz 2017 | expl. | «Ese costo no aparece en las capacidades térmicas»; C_i suave dentro del intervalo PRBS; costo en precisión; θ casi igual; corrida única por remisión al costo |
| §4 ¶11 (I4) | E4x | Tabla 6; §2.6 | **expl.** `[AUTOR, 2026-12-16]` | «De dónde viene ese costo»; sesgo confirmado; por qué se resta el error medio (nivel frente a dinámica); 0.94 → ≈ 0.64 °C, posterior y registrado en la bitácora; «error de nivel y no de dinámica» |
| §4 ¶12 (I5) | E3x | Fig. 11 | **expl.** `[AUTOR, 2026-12-16]` | ρ = +0.50 con intervalo que incluye cero, «no se puede afirmar que exista»; ninguna máscara sobre 8.4 %; «el papel de las máscaras no se pudo probar» |
| §4 ¶13 | L5, otros | Tabla S2; Brus 2010, Ampuño 2019, Camacho 2024 | lím. | Simplificaciones comunes a las ramas: retardo único, b_i, h_i en cero y déficit (86–91 %), escala de la potencia (≈ 9 %) absorbida en g_i; «las g_i no son ganancias de potencia puras» `[AUTOR, 2026-12-18]` |
| §4 ¶14 | L4, rango | Rivera 2003, Braun 2002, Rivera 2009, Banerjee 2026; Grote-Ramm 2024, Soto 2026; Roca 2008, Ampuño 2019, Camacho 2024 | hip. + lím. | Intercambio favorable para el control; «El principal límite…»: resistencias y no sol; condiciones acotadas (T_amb ≤ 1.5 °C, potencia binaria, 200–400 L/h, validación sobre 267 L/h); «Los resultados se aplican a esas condiciones» (E2 como alcance, `[AUTOR, 2026-12-18]`) |
| §4 ¶15 (I6) | L1 | Zhan 2022; TCST 2025 | **hip.** | «Dentro de esas condiciones…»; «debería» `[AUTOR, 2026-12-18]`; precaución del sesgo; L1 (predicción, no control) integrado con Zhan 2022; «la prueba que falta». Estudio 2 no anunciado |

Verificación de R5: L1–L5 y S5 siguen declarados, ahora dentro de la Discusión (¶5–¶9, ¶13–¶15).

## 5. Conclusiones

| Párrafo | C# | Ancla / R# | Estatus | Nota |
| --- | --- | --- | --- | --- |
| §5 ¶1–¶3 | H1, H1x, A3, A1, E1, E4x | — | **redactado por el autor** (P8 R13) | Redactadas por el autor el 18-12. Claude propuso ajustes y el autor los aceptó: desenlace de H1 y de la extensión, costo de 0.37 °C frente a un caudal unas 20 veces más lento, «las mismas capacidades térmicas», «los datos no mostraron que fueran incompatibles», «en un banco como este» (por el desarme), torres solares y «predecir más frío de lo real… límite superior de temperatura». Cierra la disyuntiva de §1 ¶6. El material anterior (antiguo §4 ¶1) queda como comentario en el fuente |

## Declaración de uso de IA

Redactada por Claude a pedido explícito del autor (18-12), a partir del registro de `P8_Fichas_autor.md` §4, y aprobada por el autor ese mismo día. Sigue la plantilla de Elsevier (vigente al 1-04-2026): redacción y traducción, más el uso en la investigación (literatura, diseño, código de señales, adquisición, estimación, evaluación, figuras y tablas). Las decisiones quedan atribuidas a los autores, con «los autores» en plural porque la responsabilidad es compartida. Las figuras hechas con código no se tratan como imágenes generadas por IA (decisión del autor, 18-12).

## Título y palabras clave

Título elegido por el autor el 18-12, después de varias rondas de opciones de Claude: «Experimental dynamic modeling of an indoor flat-plate collector bench with smooth and pseudo-random flow excitation». Sigue el estilo del título de la tesis de Loreto Baima. Usa «indoor flat-plate collector» para no afirmar sol real ni equivalencia con una planta solar («emulator» descartado), y evita las siglas, los dos puntos, las preguntas y las afirmaciones de resultado. Palabras clave elegidas por el autor: System identification, Bilinear model, Plant-friendly input design, Solar thermal collectors, Model predictive control, Non-inferiority test. Ninguna repite el título.

## Nomenclatura

La tabla va antes de la Introducción (18-12). Claude la extrajo del texto en inglés: 39 símbolos latinos, 4 griegos y 4 abreviaturas, con su definición y su unidad. Por decisión del autor, el índice de las réplicas pasó de $j$ a $r$ ($d_r$, RMSE$_{H,r}$), para no confundirlo con el índice de los canales del FOPDT. El cambio afecta a §2.5, a la leyenda de la figura de series y a la nomenclatura.

## Highlights

Archivo aparte, `manuscrito/Highlights.txt`, con cinco viñetas de 85 caracteres o menos (18-12). Las propuso Claude y el autor las eligió: qué se comparó, la forma bilineal frente al FOPDT, el desenlace («not shown to be worse», sin decir «non-inferior»), el costo de 0.37 °C y el caudal unas 20 veces más lento. Se reemplazó la viñeta de la pre-especificación por la ganancia operacional. Siguiendo la R12, no hay hallazgos exploratorios.

## Resumen

Redactado por el autor (436 palabras) y recortado por Claude a su pedido el 18-12: 295 palabras en español y 287 en inglés. Se mantiene la R12: el error de nivel va como «análisis exploratorio». Los límites (corrida única por excitación y banco sin sol real) quedan integrados en la oración final. Correcciones: «descartar los comandos suaves» (antes «abandonarlos», que era ambiguo), FOPDT sin sigla, «exceso tolerado de 0.5 °C», «en ningún caso resultó peor». Falta verificar el límite de palabras de la revista.

## Inicio de párrafos sin etiqueta de afirmación

El 21-12 el autor aprobó que ningún párrafo empiece con el código de una afirmación. El contenido va primero y el código queda en aposición. Son siete párrafos: en §2.5, los de H1, A1, A3 y E1; en §2.6, el de E3x y E4x; en §3.4, el de H1; y en S4, el de A3. Las etiquetas siguen definidas antes de usarse (§2.5 empieza con «The main hypothesis, H1, …»). Solo cambia la redacción, no el contenido.

## Respuesta a la revisión simulada (21-12)

El autor recibió dos informes de revisión y aprobó tratarlos por partes. Primera parte:

- «In no case did the smooth model turn out worse», en el resumen y las conclusiones, pasa a «In no case did the rule conclude that the smooth model was worse, although its error was larger in nine of the ten patterns/masks» (R2 M1, R1 menor 18). La cifra sale de la Tabla 6: $d>0$ en B, en C y en siete de las ocho máscaras de la extensión, todas salvo H. El resumen en inglés queda en 301 palabras.

Segunda parte (21-12):

- Numeración de tablas (R2 m1): el `longtable` de la nomenclatura consumía el contador, así que se agregó `\addtocounter{table}{-1}`. Las tablas van ahora de la 1 a la 5.
- Pie de la Tabla 3, parámetros bilineales (R2 m3): los intervalos no incluyen la incertidumbre del retardo.
- Margen relativo frente al piso (R1 3.1):
  - §2.5: el piso fija el margen siempre que $R_p < 1$ °C, y tolera entonces más del 50 %.
  - §3.4: el error es un 83 % mayor en B y un 53 % mayor en C.
  - §3.5: un 65 % mayor en la extensión.
  - Discusión: los veredictos dependieron del piso, que se fijó por el ruido y no por su efecto en el control.
  - Son cocientes de los RMSE publicados; no hay análisis nuevo.

Tercera parte (21-12):

- Intervalo de E4x (R2 m6): §2.6 indica que es *t* de Student sobre las ocho máscaras, como en `evaluar_extension.py`.
- El 0.64 (R1 3.7): la Discusión da la fórmula $\sqrt{\mathrm{RMSE}_H^2-\bar e_s^2}$ por máscara, promediada sobre las ocho (0.639). El 0.72 del revisor junta todas las máscaras antes de calcular.

Cuarta parte (21-12), banda del 68 % (R1 3.2, R2 M3 y m4):

- Opción A, elegida por el autor: en §2.5, la banda de una incertidumbre estándar se fijó junto con el número de réplicas. Con tres réplicas y la mayor dispersión admitida ($u_\mathrm{comb} = 0.23$ °C, según P5 §5.2), una banda del 95 % sería más ancha que el margen: con $t_{0.95,2} = 2.92$ da 0.67 °C, y con $k = 2$ da 0.46 °C. El autor confirmó que ese fue el motivo [AUTOR, 2026-12-21].
- Tabla 1: nueva columna «Band coverage» (≈68 % para H1 y A1; ≈95 % para A3; 95 % para E1 y la extensión; «--» para A2 y E2).

Quinta parte (21-12), en la Discusión:

- $g_2$ (R1 3.5): el error de escala del circuito 2 podría explicar que $g_2$ quede cerca de 1.0, con intervalos por encima de 1.
- Offsets (R2 M5): la PRBS pasó la mitad del tiempo a 200 L/h y la suave cerca de un cuarto. Son cifras descriptivas de `comando_IP.csv` (50.5 % a 200 L/h) y `comando_IS.csv` (25.3 % a 225 L/h o menos), calculadas después de los datos, y el autor decidió mantenerlas [AUTOR, 2026-12-21]. El cierre del párrafo pasa a «Except for that difference in the offsets…».
- Protocolo del FOPDT (R2 M6): parte de la ventaja de A1 podría venir de que el bilineal parte de las cuatro temperaturas medidas y el FOPDT solo de $T_4$.

Sexta parte (21-12):

- Factor 21 (R2 m8): en §2.3, «about 21 times faster than the 1.8 L/h per second». En el resumen, los highlights, la Discusión y las Conclusiones se mantiene «about twenty».
- «Patterns» frente a «masks» (R2 m10): sin cambios, por decisión del autor [AUTOR, 2026-12-21]. La Introducción ya hace el puente («the same cloud pattern, called a cloud mask»).

Séptima parte (21-12):

- Intervalo del costo (R2 m5): en la Discusión, 0.37 °C con un intervalo del 95 % de 0.18 a 0.56 °C (*t* de Student sobre las ocho máscaras, con los $d_k$ de `extension.json`). Se declara calculado después de la evaluación y fuera de toda regla. Es aritmética sobre números publicados, que el autor autorizó [AUTOR, 2026-12-21].
- Nota de la Tabla 4 (R1 menor 6): no se dan intervalos de los parámetros del FOPDT porque ninguna afirmación los usa; entra en A1 y A1x solo por su error de predicción.

Octava parte (21-12), flujo de la Discusión. Se volvió a correr el análisis del documento, con resultados en el scratchpad y sin reemplazar `analisis_documento/resultados/`. Las transiciones débiles son las mismas del 18-12, pero los párrafos del costo y de las simplificaciones habían quedado como los más largos del cuerpo. Cambios:

- Las oraciones del 50 % y del piso pasan del párrafo del costo al de las bandas, con «The outcome also depends on the margin» y con «the error of the smooth model» en lugar de «the cost».
- El párrafo de las simplificaciones se divide en dos: retardo y offsets, por un lado, y pérdidas, escala y $g_2$, por otro, con el conector «Another common simplification is that…».
- La hoja de ruta de la Introducción agrega «together with its limitations».

Segunda ronda de la revisión simulada (21-12). Los dos revisores recomiendan aceptar con correcciones menores, y lo único que bloquea es *Data availability* (falta el DOI). Cambios:

- Fracciones del párrafo de los offsets, con el mismo umbral (R2 N2): «half of its time at 225 L/h or less, all of it at 200 L/h, and the smooth run about a quarter» (50.5 % y 25.3 %).
- Pie de la Tabla 4: $\bar T_4 = 27.34$ °C (R1 3).

Los demás avisos de notación ($\hat d$, $n_\mathrm{comb}$, $\tilde e$, $d_t$, $T_A$, $s(T_k)$, $R_\rho$) se revisaron en el fuente y en el PDF renderizado, y están correctos: son artefactos de la extracción de texto que hicieron los revisores. N3 (alcance del caudal en las Conclusiones) no se agrega, por decisión del autor [AUTOR, 2026-12-21].

## Disponibilidad de datos y CRediT (21-12)

- **Paquete en Mendeley Data**, por decisión del autor [AUTOR, 2026-12-21]. DOI reservado 10.17632/x58k9jmm5p.1 (V1, en borrador). Autores del conjunto de datos: Loreto Baima y Jesús García. Yen Chean Soo Too queda fuera por la sensibilidad de CSIRO sobre datos. Arévalo y Barraza quedan fuera porque no generaron ni curaron los datos.
- **Data availability:** texto con el DOI y el contenido del paquete, incluidas las huellas de la Tabla S4.
- **Tabla S4:** el pie y la nota ya no remiten a commits del repositorio, que no es público. Las huellas se comprueban con el paquete, y se aclara de dónde vienen las fechas.
- **CRediT:** se quitó *Resources* a Arévalo y a Barraza. El autor lo había puesto por el tiempo que invirtieron, y CRediT reserva ese rol para aportes materiales [AUTOR, 2026-12-21].
- $T_\mathrm{amb}$: como todas las $h_i$ quedaron en cero, no influye en las predicciones del bilineal (R1 3.4). Se corrige «dos entradas medidas» por $T_0$ en §2.2, en el primer párrafo de la Discusión y en S2.

## 6. Pendiente

| Parte | Responsable | Restricción principal |
| --- | --- | --- |
| Título, highlights, Resumen | Autor | H1 = PAR y H1x no concluyente sin suavizar (R6); sin I4–I7 como hallazgos (R12) |
| Conclusiones | Autor | Solo H0 mediante H1 y H1x y sus apoyos (R7) |
| §2.8 Pre-especificación y desviaciones | Autor | **Omitida** por decisión del autor (17-12); su contenido quedó en §2.5, §2.6, §2.7, Tabla 2 (desviación 4 completada) y Tabla S3 |
| Filas de esas partes en esta tabla | Claude, al recibir el texto | — |

## Medición de T1 (22-12)

Otro agente informó que la medición de $T_1$ responde lento. Se verificó con los ensayos a caudal fijo de la campaña: t63 de $T_1$ entre 118 y 175 s, frente a 54 a 98 s de $T_2$, aguas abajo; en NL300, $T_1$ sube 2.65 °C y $T_2 - T_1$ sube 4.39 °C. Son cifras descriptivas, calculadas después de la evaluación. El costo de `estimar_modelos.py` incluye $T_1$ con igual peso. Cambios en la Discusión, aprobados por el autor [AUTOR, 2026-12-22]:

- Simplificaciones: la medición de $T_1$ es otra posible fuente del sesgo, sin afirmar la causa; explica también $g_2 > 1$ y que $g_1$ sea el menor de los cuatro; el cierre menciona los offsets y $T_1$.
- Capacidades térmicas: la concordancia vale como propiedad física solo para $C_3$ y $C_4$.
- No se vuelven a estimar los modelos sin $T_1$, por coherencia con la respuesta a los revisores (sin análisis de predicción post hoc).

