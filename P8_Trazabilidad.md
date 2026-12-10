# P8 — Tabla de trazabilidad por párrafo (Estudio 1)

Manuscrito: `manuscrito/Paper_Loreto_Baima.tex`. Metodología: P8, «Registro mínimo» (párrafo → C# → ancla → estatus). Sirve para verificar R1, R2, R6, R7 y R12 y para la auditoría de P9.

**Estado: parcial — 2026-12-09; pendiente de regenerar tras la reestructuración del 2026-12-10 y los resultados de la extensión** (secciones, tablas y figuras renumeradas: ver P7 v1.5). (figuras renumeradas tras agregar el esquema del banco como Fig. 2). Cubre Introducción, Métodos, Resultados y Discusión. Faltan Resumen, highlights, Conclusiones y la declaración de transparencia, que redacta el autor. Elaborada por Claude a partir del texto compilado. Los estatus de las interpretaciones (I1–I7) son los que decidió el autor.

Estatus: **conf.** = confirmatorio; **expl.** = exploratorio; **ctx** = contexto con R#; **hip.** = hipótesis no probada; **met.** = descripción del método o del protocolo (sin claim); **desc.** = descripción de datos sin interpretación; **lím.** = límite (medido o declarado) o premisa.

## 1. Introducción

| Párrafo | C# | Ancla / R# | Estatus | Nota |
| --- | --- | --- | --- | --- |
| §1 ¶1 | X2 | Roca 2008, Ampuño 2018, Ampuño 2019; Medinelli 2007 | ctx | Estructura bilineal establecida; Medinelli respalda su propia frase |
| §1 ¶2 | — | Brus 2010, Chook 2007, Núñez-Reyes 2005, Leconte 2012 | ctx | Motivación de P1, una cita por motivo |
| §1 ¶3 | X1, X4 | Braun 2002, Rivera 2009; Bagle 2026, Larsson 2015; Roca 2008, Ampuño 2019 | ctx | **Enunciado de novedad** con los mismos R# que P1 (R3 de P8) |
| §1 ¶4 | H0 (C0), C7, C1 | — | met. | Pregunta, expectativa y diseño; anticipa los apoyos sin dar resultados |

## 2. Métodos

| Párrafo | C# | Ancla / R# | Estatus | Nota |
| --- | --- | --- | --- | --- |
| §2 intro | todos | **Fig. 1** (diagrama de la metodología) | met. | Procedimiento y fechas; referencia a la Tabla 1 |
| §2.1 ¶1–3 | S4, X5 | **Fig. 2** (esquema del banco) | met. | Banco, circuito y adquisición; parafraseado del artículo anterior del autor (no publicado, sin cita) |
| §2.1 ¶2 | S1, L5 | Eq. (1); Tabla S1 | met. + lím. | Potencia medida y K diaria; L5 mencionado donde aparece (regla 11 del autor) |
| §2.1 ¶3 | — | Tabla 2 | met. | Recableado de la v1.10 |
| §2.2 ¶1 | S4 | Eq. (2); Roca 2008, Ampuño 2018/2019; Tabla S4 | met. + ctx | Modelo bilineal y desfases b_i |
| §2.2 ¶2 | — | — | met. | Estimación (contrastada con `estimar_modelos.py`) |
| §2.2 ¶3 | C3 | Künsch 1989 | met. | Bootstrap por bloques |
| §2.2 ¶4 | C1 | Ljung 1999 | met. | FOPDT |
| §2.2 ¶5 | — | Tablas S2–S3 | met. | Congelación del 3‑12 |
| §2.3 ¶1 | C2 | Fig. 3a; Braun 2002, Rivera 2009 | met. | Señales y justificación del límite de 2 L/(h·s) |
| §2.3 ¶2 | — | Fig. 3c | met. | Máscaras y por qué dos |
| §2.4 ¶1 | C7 | — | met. | Matriz de corridas y orden alternado |
| §2.4 ¶2 | E2 | — | met. | Justificación de n_rep = 3 (piloto 0.12 °C) |
| §2.4 ¶3 | — | lista V1–V4 | met. | Reposo, transitorio y compuertas |
| §2.5 ¶0 | C0–C4, C7 | **Tabla 1** (claims) | met. | Define H1, A1–A3, E1–E2 con estatus y regla |
| §2.5 ¶1 | E1, E3 | — | met. | Métrica RMSE_H (contrastada con `evaluar_c0_c1.py`) |
| §2.5 ¶2 | V5 / E4 | — | met. | Compuerta V5 |
| §2.5 ¶3 | C0 | Eq. (3); GUM 2008 | met. | u_comb, margen justificado, regla y combinación |
| §2.5 ¶4 | C1, C7, C3 | — | met. | Reglas de los demás claims |
| §2.5 ¶5 | C0, C1, V5 | Tabla S3 | met. | Diseño congelado; scripts fijados antes de leer la validación |
| §2.6 ¶1 | — | Tabla 2 | met. | Log de robustez (R4 de P8) |
| §2.6 ¶2 | PA1–PA6, V3 | Tabla 3 | met. | Paridad medida y origen de las tolerancias (por confirmar con el autor) |
| §2.7 | — | — | **pendiente** | Declaración de transparencia: la redacta el autor (R13) |

## 3. Resultados

| Párrafo | C# | Ancla / R# | Estatus | Nota |
| --- | --- | --- | --- | --- |
| §3.1 | C7 | **Fig. 4** (ancla principal) | conf., sostenido | K, cociente e intervalo frente a 1.5 |
| §3.2 | C2 | **Fig. 3a** (ancla principal) | conf., se cumple | Tasa, saltos y rango sobre el archivo de comando |
| §3.3 ¶1 | V5 / E4 | **Fig. 5a** (ancla principal); Tabla 4 | conf., cumple | R_p frente a persistencia y FIT_H |
| §3.3 ¶2 | C1 | **Fig. 5b** (ancla principal) | conf., sostenido | d̄₁ ± u_comb |
| §3.4 ¶1 | C0 | Fig. 6a; Tabla 4 | desc. | RMSE_H por rama, margen M y σ_d |
| §3.4 ¶2 | C0, L3 | **Fig. 6b** (ancla principal) | conf., **PAR**; L3 | Veredicto por máscara y combinado (R6) |
| §3.4 ¶3 | C0 | Tabla 4 | desc. | Errores medios, sin explicarlos (R2) |
| §3.4 ¶4 | C0, C1, E4 | Fig. 7 (series; ancla secundaria, RED v1.2) | desc. | Hechos de la figura; con RMSE_H de las réplicas mostradas |
| §3.5 ¶1 | C3 | **Fig. 8** (ancla principal); Tabla S2 | expl., sostenido | Solapamiento y ancho de los intervalos |
| §3.5 ¶2 | C4 | valor en texto (0 instantes en 200–267 L/h) | expl., no evaluable | — |

Verificación de R2: ningún párrafo de Resultados usa lenguaje causal ni de mecanismo (escaneo del 2026-12-09).

## 4. Discusión

| Párrafo | C# | Ancla / R# | Estatus | Nota |
| --- | --- | --- | --- | --- |
| §4 ¶1 (I1) | C7, C1 | Figs. 4 y 5; Roca 2008, Ampuño 2018/2019 | conf. + ctx | Estructura bilineal respaldada |
| §4 ¶2 (I2) | C0; X1 | Bagle 2026, Larsson 2015 | ctx | Acota los trabajos previos a una máscara; no generaliza |
| §4 ¶3 (I3) | C3 | Fig. 8 | expl. | «is consistent with»; no separable de la variabilidad entre corridas |
| §4 ¶4 (I4, I5) | — | Tabla 4; diseño de las máscaras | **hip.** | Declaradas como no probadas; no deben ir al Resumen ni a Conclusiones (R12) |
| §4 ¶5 (I6, I7) | — | L1 | **hip.** | Implicación práctica y déficit de energía |
| §4.1 ¶1 | — | — | lím. | Introducción de la subsección |
| §4.1 L1 | L1 | Zhan 2022 | lím. (declarado) | — |
| §4.1 L2 | L2 | — | lím. (declarado) | Una campaña, una identificación por rama |
| §4.1 L3 | L3 | Fig. 6b | lím. (**medido**) | Alcance del PAR |
| §4.1 L4 | L4 | Roca 2008, Ampuño 2019 | lím. (declarado) | — |
| §4.1 L5 | L5 | — | lím. (declarado) | — |
| §4.1 S5 | S5 | Tabla 3 | lím. (premisa sin respaldo) | Diferencias de reposo y de cableado |
| §4.1 otros | — | Tabla S4 | lím. | T_amb, h_i, déficit de energía, b_i, C4, rango |

Verificación de R5: la subsección «Limitations and scope» agrupa L1–L5 y S5.

## 5. Pendiente

| Parte | Responsable | Restricción principal |
| --- | --- | --- |
| Título, highlights, Resumen | Autor | C0 = PAR sin suavizar (R6); sin I4–I7 (R12) |
| Conclusiones | Autor | Solo H0 mediante C0 y sus apoyos (R7) |
| Declaración de transparencia (§2.7) | Autor | R13 |
| Filas de esas partes en esta tabla | Claude, al recibir el texto | — |
