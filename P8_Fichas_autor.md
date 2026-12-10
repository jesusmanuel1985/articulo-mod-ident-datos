# P8 — Fichas para las partes no delegables del manuscrito (Estudio 1)

Manuscrito: `manuscrito/Paper_Loreto_Baima.tex`. Metodología: sección P8 (R6, R7, R12, R13 y la lista «No delegable»).
Estas fichas reúnen los hechos, las cifras exactas y las restricciones. **El texto lo redacta el autor**; Claude lo revisa después (concordancia numérica, escaneo léxico, R6, R7, R12).

Preparadas por Claude el 2026-12-09.

**Etiquetas del artículo (usar estas en el Resumen, los highlights y las Conclusiones):** C0 = **H1**, C1 = **A1**, C2 = **A2**, C7 = **A3**, C3 = **E1**, C4 = **E2** (Tabla 1 del manuscrito). Los límites van con su título descriptivo, sin L#. Las corridas, con nombre descriptivo (smooth/PRBS identification run, validation runs, fixed-flow runs, daily current check).

---

## 1. Resumen (Abstract)

La metodología pide **cinco oraciones**. Elsevier suele limitar el resumen a unas 250 palabras (verificar en la guía de la revista).

| Oración | Contenido | Hechos y cifras disponibles | Fuente |
| --- | --- | --- | --- |
| 1. Contexto y brecha | Modelos para MPC de campos de colectores con caudal manipulado (bilineales); identificar es costoso; trabajos previos con baja perturbación usaron modelos lineales en la entrada | Enunciado de novedad de P1; Introducción, párrafos 1–2 | P1, P2 (X1, X2) |
| 2. Pregunta e hipótesis (C0) | ¿El bilineal identificado con un comando limitado a 2 L/(h·s) predice T4 a 1000 s con RMSE ≤ máx(1.5·R_p, R_p + 0.5 °C)? | H = 1000 s; margen híbrido; 2 máscaras × 3 réplicas | P0 (H0 v1.1), P2 |
| 3. Método y paridad | Banco de 4 colectores en serie, potencia binaria medida; dos ramas de identificación con la misma máscara; validación en lazo abierto con una secuencia PI; reglas congeladas antes de los datos | 6 corridas de validación en 3 días; Ts ≈ 2.2 s | P5, Tabla 2 |
| 4. Resultado principal ± u_comb | **C0 = PAR**: sostenido con la máscara C, **no concluyente** con la B | C: d̄ = 0.30 ± 0.12 °C (m = 0.5 °C). B: d̄ = 0.48 ± 0.06 °C (cruza m). Referencia: R_p = 0.58 y 0.57 °C; FIT_H 84 % y 72 %. Apoyos: C1 (d̄₁ = −0.57 ± 0.06 y −0.70 ± 0.04 °C) y C7 (K(200)/K(400) = 1.96, intervalo 1.82–2.10) | Fig. 4, Tabla 3; Fig. 3; Fig. 2 |
| 5. Límite principal | Solo error de predicción, no control (L1); resultado acotado a una de dos realizaciones de nubes (L3) | — | P2 (L1, L3) |

**Restricciones**
- El estado de C0 debe decirse tal cual: «partially supported» o «supported for one of the two masks and inconclusive for the other». No vale «the smooth excitation performs as well as PRBS» (R6, P8.SUAVIZ).
- **No incluir** las hipótesis I4–I7: el sesgo del modelo suave, las diferencias entre las máscaras B y C, el reemplazo práctico de PRBS en MPC y el déficit de energía (R12).
- Sin verbos aspiracionales (contribute, explore, advance, develop, study, investigate) ni adjetivos de grado sin cifra (R8, R9).
- Cada cifra debe coincidir con la Tabla 3, las Figuras 2–4 y los JSON de P6 (R10).

## 1b. Highlights

La mayoría de las revistas de Elsevier los piden: 3 a 5 frases de hasta unos 85 caracteres con espacios (verificar en la guía de la revista). Son lo primero que «promete» el artículo (regla 9 del autor: no prometer más de lo que se mostró).

- Mismas restricciones que el Resumen: C0 tal cual (PAR) y sin hipótesis I4–I7.
- Candidatos de contenido (el autor redacta): la ganancia potencia→T4 cae con el caudal (C7, cociente 1.96); el bilineal tiene la mitad del error del FOPDT (C1); la excitación suave queda dentro del margen en una de dos máscaras (C0, PAR); diseño y reglas congelados antes de los datos.
- Regla 8 del autor: escribir primero el mensaje central en 3–5 frases; título, Resumen, highlights y Conclusiones salen de ahí.

## 2. Conclusiones

**Qué deben hacer (R7):** responder a H0 mediante el estado de C0 y sus apoyos inmediatos (C1, C2, C7), sin claims nuevos ni extrapolaciones.

| Elemento | Estado | Cifra clave |
| --- | --- | --- |
| C0 | **PAR**: sostenido con la máscara C; no concluyente con la B (L3) | C: 0.30 ± 0.12 °C; B: 0.48 ± 0.06 °C; m = 0.5 °C |
| Validez de la referencia (V5) | Cumple en ambas máscaras | FIT_H 84.1 % (B) y 72.0 % (C); persistencia 5.11 y 3.36 °C |
| C1 | Sostenido | d̄₁ = −0.57 ± 0.06 (B) y −0.70 ± 0.04 °C (C) |
| C2 | Se cumple | Tasa máx. 1.8 L/(h·s) ≤ 2; saltos ≥ 100 L/h; 200–400 L/h |
| C7 | Sostenido | K = 3.95, 2.64 y 2.01 °C/kW; cociente 1.96 [1.82, 2.10] > 1.5 |
| C3 (exploratorio) | Sostenido | Solo si se menciona, con su etiqueta |
| C4 (exploratorio) | No evaluable | — |

**Restricciones**
- Mencionar el límite principal (L1 y L3).
- No presentar como conclusión la implicación práctica (I6) ni las explicaciones del resultado de B (I4, I5). Si se nombra el trabajo futuro (lazo cerrado con MPC, más realizaciones de nubes), debe ir como trabajo futuro, no como hallazgo.

## 3. Declaración de transparencia (Métodos, §2.7)

R13 exige cuatro elementos: la etiqueta de cada claim, los datos vistos y el anclaje en modo B, las fechas del diseño frente a la adquisición y el uso de IA.

**Etiquetas:** C0, C1, C2 y C7 son confirmatorios; C3 y C4 son exploratorios. C0 tiene la misma etiqueta que H0 (confirmatoria).

**Modo:** A (campaña principal). Ningún dato de validación existía al formular los claims ni al fijar las reglas. No aplica el anclaje de modo B.

**Fechas** (Tabla S3):

| Hito | Fecha |
| --- | --- |
| H0 v1 (P0 cerrada) | 2026-11-02 |
| P1 (búsqueda ejecutada y cerrada) | 2026-11-03 |
| P5 v1 congelada (claims, métrica, reglas, compuertas, n_rep) | 2026-11-04 |
| Primera corrida del E-set (K r1) | 2026-11-27 |
| Identificación (IS, IP) y NL | 2026-12-02 |
| Modelos congelados | 2026-12-03 |
| Validación (VB r1–r3, VC r1–r3) | 2026-12-06 a 2026-12-08 |
| P5 v1.11 (precisiones de V5) y scripts de V5 y de C0/C1 fijados | 2026-12-09, antes de leer la validación |

**Desviaciones declaradas:** las cinco de la Tabla 1, más el horario de IS y el de VC r1. Ninguna cambió una compuerta, una regla ni los datos de una corrida válida.

**Cómo describir el preregistro (honestidad):** las versiones se registraron en un sistema de control de versiones desde el 13‑11; v1–v1.2 (4‑11) son anteriores al primer commit. **No hubo registro externo** (OSF u otro) antes de adquirir los datos. Redacción sugerida, para que el autor la decida: «design versions frozen and tracked in version control» y no «pre-registered» en el sentido de un registro público.

**Uso de IA:** ver la sección 4.

## 4. Registro de uso de IA (para la declaración de Elsevier)

Elsevier pide una sección «Declaration of generative AI and AI-assisted technologies in the writing process», normalmente antes de las referencias. Su texto modelo es, aproximadamente: «During the preparation of this work the author(s) used [tool] in order to [reason]. After using this tool, the author(s) reviewed and edited the content as needed and take(s) full responsibility for the content of the publication.» **Hay que verificar el texto y el alcance vigentes en la guía de la revista**; en particular, la política sobre figuras (aquí las figuras son gráficos de datos generados por código, no imágenes generativas).

Herramienta: Claude (Anthropic), en Claude Code. Lo que hizo Claude en cada fase y lo que decidió el autor:

| Fase | Claude | Autor |
| --- | --- | --- |
| P0 (H0) | Borrador del formulario y análisis de riesgos (trivialidad, horizonte) | Pregunta, criterio, margen, H, restricciones |
| P1 (novedad) | Ejecución de la búsqueda según el protocolo, cribado, lectura y registro de precedentes, borrador del veredicto y del enunciado | Protocolo, criterios, veredicto y enunciado aprobados |
| P2–P4 (claims, jerarquía, evidencia) | Descomposición en claims, grafo, propuestas de premisas y de evidencia | Tipos, claim raíz, destinos, premisas, decisiones |
| P5 (diseño) | Redacción de las versiones del diseño, código de generación de señales y de adquisición, análisis de validez de cada corrida | Todas las decisiones de diseño, congelación de versiones y clasificación de cada corrida |
| P6 (análisis) | Código de estimación y de evaluación (V5, C0, C1, C3, C7), ejecución y propuesta de desenlaces | Aprobación de detalles de implementación, confirmación de desenlaces, retorno PAR |
| P7 (figuras y tablas) | Scripts de figuras y tablas, esqueleto del manuscrito, propuesta de anclas | Anclas (C0 en F4b), ubicaciones, F-set congelado |
| P8 (redacción) | Borradores de Introducción, Métodos, Resultados, Discusión (con los estatus del autor) y bibliografía; controles léxico y numérico | Resumen, Conclusiones, declaración de transparencia, estatus de las interpretaciones, revisión de todo el texto |

Sugerencia: declarar el uso en el análisis y en la redacción, no solo en la corrección de estilo, porque Claude produjo código de análisis y borradores de secciones completas.

## 5. Otros campos del autor

- **Título:** directo, centrado en el sistema y el observable de H0, sin adjetivos elogiosos (P8).
- **Autores y afiliaciones; palabras clave.**
- **Data availability:** depende del repositorio elegido (Mendeley Data o Zenodo) y del DOI reservado.
- **Verificación de referencias:** 8 entradas de `references.bib` marcadas «VERIFICAR». De ellas, GUM, Ljung y Künsch ya se citan en Métodos.

## 6. Pendiente para cuando el texto esté estable

- **Tabla de nomenclatura** `[AUTOR, 2026-12-09: diferida]`. Se arma al final (después de las partes del autor y de la revisión de los coautores), extrayendo del `.tex` todos los símbolos y abreviaturas usados, con unidad y definición. Antes de eso, confirmar si la revista elegida la exige y dónde la ubica.
