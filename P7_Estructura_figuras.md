# P7 — Estructura y plan de figuras · Banco de emulación termosolar (Tesis Loreto Baima) · Estudio 1

Entrada: C-set v1.8 (`P2_Claims.md`), J2.5 (`P3_Jerarquia.md`), E-set (`P4_Evidencia.md`), P5 v1.11 (`P5_Diseno.md`), resultados de P6 (`campana/resultados/`, `datos_campana/bitacora_campana.md`), enunciado de novedad y R# de P1 (`P1_Brecha_novedad.md`).
Metodología: `Metodologia-desarrollo-de-articulo-cientifico.md`, sección P7.

**Estado: F-set v1.5 CONGELADO — 2026-12-10** (v1.5: retorno RED desde P8 por los cambios de estructura aprobados por el autor: parámetros de los modelos al cuerpo como Tablas 4 y 5, junto con E1; claims de la extensión en la Tabla 1; diagrama con los pasos (8) y (9) de la extensión; subsección de resultados de la extensión pendiente de datos). Versiones anteriores en el historial.

---

## 1. Esqueleto argumental

1. **Introducción.** Contexto X1–X5 con sus R#. Motivación de P1: el ensayo en plantas solares es escaso y la excitación persistente degrada el control. Brecha y enunciado de novedad (P1, aprobado el 2026-11-03). Pregunta H0.
2. **Métodos.**
   - 2.1 Banco: 4 colectores emulados con resistencias, caudal manipulado, sensores; potencia medida Q_i = estado·R_i·I_i² (E8, S1) y cableado de la v1.10.
   - 2.2 Modelos: bilineal (S4, b_i de §5.6, T_amb medida) y FOPDT; estimación con el código congelado.
   - 2.3 Señales: rama suave (C2), PRBS y máscaras de nubes A, B y C (F1).
   - 2.4 Protocolo: matriz de corridas, K diaria, reposo, compuertas V1–V5, exclusiones y horario.
   - 2.5 Métrica, incertidumbre (u_comb, GUM) y reglas de desenlace preregistradas (§5.1–§5.4).
   - 2.6 **Tabla de paridad** (T2) y **log de robustez** (T1).
3. **Resultados**, en el orden de dependencia de J2.5 (R7):
   - 3.1 **C7**: no linealidad medida, que respalda a S4 y a la estructura bilineal (F2).
   - 3.2 **C2**: la señal suave cumple su definición (F1, panel de comandos).
   - 3.3 **V5 / E4 y C1**: el bilineal-PRBS supera a la persistencia y al FOPDT (F3).
   - 3.4 **C0**: no inferioridad de la rama suave, **PAR** (F4); L3 visible en la figura.
   - 3.5 **C3 y C4**, exploratorios, que interpretan a C0 (F5 y valor en texto).
4. **Discusión y límites.**
   - Todos los L: L1, L2, L3 (medido), L4 y L5.
   - S5 sin respaldo, con los valores de paridad medidos.
   - Alcance del PAR: B y C son realizaciones del mismo procedimiento.
   - Hallazgos laterales: h_i no identificables y balance de energía ≈ 86–91 %.
   - Hipótesis posteriores, sin rango de claim: sesgo del bilineal-suave y diferencias de diseño entre las máscaras.
   - Trabajo futuro: Estudio 2 (MPC en lazo cerrado) y más realizaciones de nubes.

## 2. Matriz de anclas

| Claim | Estado reportado | Ancla principal | Ubicación | Anclas secundarias |
| --- | --- | --- | --- | --- |
| C7 | sostenido | **F2**: K(200), K(300), K(400) ± 2u y R = 1.963 [1.824, 2.101] frente a 1.5 | cuerpo | valor en texto |
| C2 | se cumple | **F1b**: comando IS con tasa ≤ 2 L/h·s, saltos ≥ 100 L/h y rango 200–400 L/h marcados | cuerpo | manifiesto de señales (supl.) |
| C1 | sostenido | **F3b**: d̄₁ ± u_comb por máscara frente a 0, con las réplicas | cuerpo | T3 |
| E4 / V5 (validez de C1 y de la referencia de C0) | cumple | **F3a**: RMSE_H del bilineal-PRBS frente a la persistencia, y FIT_H por máscara | cuerpo | T3 |
| **C0** | **parcial (PAR)** | **F4b**: d̄ ± u_comb por máscara frente al margen m = 0.5 °C, con las réplicas `[AUTOR, 2026-12-09]` | cuerpo (R11) | F4a (apoyo: magnitud absoluta de los errores), T3 |
| L3 (medido) | B: no concluyente | la misma F4b: la barra de B cruza la línea de m | cuerpo (R6, R11) | Discusión |
| C3 | sostenido (exploratorio) | **F5**: intervalos al 95 % de C1–C4 por rama | cuerpo `[AUTOR, 2026-12-09]` | c3.json |
| C4 | no evaluable | valor en texto: 0 instantes con caudal medio en 200–267 L/h en las 6 corridas | cuerpo (Resultados 3.5) | Discusión |
| L1, L2, L4, L5 | declarados | declaración en límites | cuerpo (Discusión) | — |
| S5 (sin respaldo, acota C0) | — | declaración en límites, con la paridad medida (V3, PA1, PA6) | cuerpo (Discusión) | T2 |

## 3. Fichas de display items

### T1 — Log de robustez (Métodos, R9)

- **Filas:** cada corrida del E-set y cada intento: K r1–r11, NL (intento 1 INV y NL200/400/300), IS, IP (intento 1 INV), VB r1 (intentos 1 y 2 INV), VB r2–r3 y VC r1–r3.
- **Columnas:** fecha, versión de P5, veredicto, causa de la INV, ¿consume N?, desviación declarada.
- **Pie:** las desviaciones 1–5 de P5 §8 y los horarios de IS y VC r1.
- **Incertidumbre:** no aplica (registro).

### T2 — Paridad (Métodos, R9)

- **Filas:** PA1–PA6 de C0 y PA de C1.
- **Columnas:** implementación, tolerancia, valor medido y si cumple.
  - PA1: T0 0.72 °C y T amb 0.40 °C entre IS e IP.
  - PA6: muestras útiles, 0.79 %.
  - V3 de la validación: T amb media 22.9–23.7 °C frente a 23.94 °C.
- **Incertidumbre:** no aplica (cumplimiento de tolerancias).

### F1 — Señales de excitación (Métodos; ancla de C2 en el panel b)

- **(a)** Máscaras A, B y C: estado de R1–R4 en el tiempo (0–6000 s), con la fracción del tiempo con las 4 encendidas anotada (descriptiva).
- **(b)** Comando de caudal de IS (suave) y de IP (PRBS), en L/h, frente al tiempo. Se marcan 200 y 400 L/h y la tasa máxima de 1.8 L/h·s frente al tope de 2.
- **(c)** Comando de la validación (`comando_V`).
- **Incertidumbre:** no aplica (señales programadas, archivos con hash).
- **Auto-explicación:** «la rama suave recorre el mismo rango que la PRBS con tasa limitada».

### F2 — No linealidad (C7)

- **Tipo:** barras o puntos de K_b en °C/kW frente al caudal (200, 300 y 400 L/h), con ± 2u. Recuadro con R = K(200)/K(400) y su intervalo [R − U, R + U].
- **Contraste:**
  - línea en 1.5, el umbral de C7;
  - línea en 2, la predicción del balance sin pérdidas;
  - línea en 1, un sistema lineal.
- **Auto-explicación:** «la ganancia potencia→T4 cae con el caudal, como predice el término bilineal».

### F3 — Calidad de la referencia y C1

- **(a)** RMSE_H (°C) del bilineal-PRBS y de la persistencia por máscara, con las réplicas como puntos y el FIT_H anotado.
- **(b)** d̄₁ = RMSE_H(bilineal-PRBS) − RMSE_H(FOPDT-PRBS) por máscara, con ± u_comb, las 3 réplicas como puntos y una línea en 0 (umbral de C1).
- **Referencia (R5):** FOPDT-PRBS (b) y persistencia (a).
- **Auto-explicación:** «el modelo de referencia es bueno y el bilineal supera al lineal».

### F4 — C0: no inferioridad de la rama suave (ancla de C0 y de L3)

- **(a)** RMSE_H (°C) del bilineal-suave y del bilineal-PRBS por máscara, con las réplicas, y la marca M = máx(1.5·R_p, R_p + 0.5) en cada máscara.
- **(b)** d̄ = R_s − R_p por máscara, con ± u_comb, réplicas como puntos y líneas verticales en 0 y en el margen m = 0.5 °C. Se rotula el desenlace por máscara: C «sostenido», B «no concluyente (L3)».
- **Contraste y límite visible (R5, R6):** la barra de B cruza m, que es la frontera de L3.
- **Auto-explicación:** «con C la diferencia queda dentro del margen; con B la incertidumbre cruza el margen».

### F5 — C3 (exploratorio)

- **Tipo:** intervalos al 95 % de C1–C4 (kJ/K) por rama (suave y PRBS), lado a lado, con el estimado puntual.
- **Auto-explicación:** «las capacidades estimadas no difieren entre ramas; los intervalos de la rama suave son más anchos».

### T3 — RMSE_H por réplica (Resultados, soporte de C0, C1 y E4)

- **Filas:** VB r1–r3 y VC r1–r3.
- **Columnas:** RMSE_H del bilineal-suave, del bilineal-PRBS, del FOPDT y de la persistencia; s(T4); FIT_H del PRBS; error medio de cada modelo.
- **Incertidumbre:** valores individuales por réplica; la incertidumbre de los agregados está en F3 y F4 (justificación R4).

## 4. Material suplementario (inventario justificado)

| Ítem | Contenido | Por qué suplementario |
| --- | --- | --- |
| S-T1 | K r3–r11: transmisor frente a DIN, 8 comparaciones por día | Respaldo de S1; en el cuerpo basta el resumen (máx. 2.4 % frente al 5 %) |
| S-T2 | Parámetros de los tres modelos con intervalos bootstrap y retardos | Detalle de §5.0; C3 ya tiene su ancla en F5 |
| ~~S-F1~~ | Serie temporal de una réplica por máscara | **Pasó al cuerpo como F6** (RED desde P8, v1.2) `[AUTOR, 2026-12-09]` |
| S-T3 | b_i de NL, balance de energía y desfase a potencia cero | Detalle de §5.6 y de los hallazgos laterales |
| S-T4 | Cronología del preregistro: versiones de P5 con fecha, cambio, SHA-256 y datos existentes `[AUTOR, 2026-12-09: v1.1]` | Respaldo de que las reglas se fijaron antes de ver la validación; detalle que no cabe en Métodos |

## 5. Control de integridad

### Inventario final (F-set v1)

| Ítem | Archivo | Generado por | Ubicación |
| --- | --- | --- | --- |
| F0 (Fig. 1 del manuscrito) | TikZ dentro de `manuscrito/Paper_Loreto_Baima.tex` (`fig:bench`) | a mano, adaptado del esquema del artículo anterior del autor | Métodos §2.1 (sostiene S4 y S1; contexto X5) |
| F1 | `figuras/F1_senales.{pdf,png}` | `campana/figuras_p7.py` | Métodos (ancla de C2 en F1a) |
| F2 | `figuras/F2_no_linealidad.{pdf,png}` | `campana/figuras_p7.py` (K_b con `analisis_bloque_nl.py`) | Resultados (C7) |
| F3 | `figuras/F3_referencia_C1.{pdf,png}` | `campana/figuras_p7.py` (`v5.json`, `c0_c1.json`) | Resultados (E4/V5, C1) |
| F4 | `figuras/F4_C0.{pdf,png}` | `campana/figuras_p7.py` (`c0_c1.json`) | Resultados (C0, ancla F4b; L3) |
| F6 | `figuras/F6_series.{pdf,png}` | `campana/figuras_p7.py` (réplica con d_j más cercano a d̄ de cada máscara) | Resultados, después de F4 (ancla secundaria de C0, C1 y E4; v1.2) |
| F5 | `figuras/F5_C3.{pdf,png}` | `campana/figuras_p7.py` (`c3.json`) | Resultados (C3) |
| T1 | `manuscrito/Paper_Loreto_Baima.tex` (`tab:robustness`) | a mano desde la bitácora y P5 §7–§8 | Métodos |
| T2 | `manuscrito/Paper_Loreto_Baima.tex` (`tab:parity`) | a mano desde la bitácora y P5 §6 | Métodos |
| T3 | `manuscrito/Paper_Loreto_Baima.tex` (`tab:rmse`) | `campana/tablas_p7.py` (`v5.json`, `c0_c1.json`) | Resultados (soporte de C0, C1, E4) |
| Tabla S1 (S-T1) | `manuscrito/Paper_Loreto_Baima.tex` (`tab:s-k`) | `campana/tablas_p7.py --supl` (CSV crudos de K y `datos_campana/k_lecturas_din.csv`) | Suplementario |
| Tablas S2 y S3 (S-T2) | `manuscrito/Paper_Loreto_Baima.tex` (`tab:s-bil`, `tab:s-fopdt`) | `campana/tablas_p7.py --supl` (`estimacion.json`) | Suplementario |
| Tabla S4 (S-T3) | `manuscrito/Paper_Loreto_Baima.tex` (`tab:s-energy`) | a mano desde `estimacion.json` y la bitácora (C7) | Suplementario |
| Tabla S5 (S-T4) | `manuscrito/Paper_Loreto_Baima.tex` (`tab:s-prereg`) | a mano desde P5 (historial), `estado.json` y la bitácora | Suplementario |

Ancho: F1–F5 a una columna (8.5 cm); verificación numérica de las figuras contra la bitácora y los JSON de P6 hecha el 2026-12-09 (única diferencia: R de C7 = 1.962 frente a 1.963 por redondeo, sin valor escrito en la figura).

### Verificación R1–R12

| R | Resultado |
| --- | --- |
| R1 | Cumple: cada claim activo tiene un ancla principal (sección 2); C4 en texto, como no evaluable |
| R2 | Cumple: todo sale de datos de P6 con hash; sin datos pendientes |
| R3 | Cumple: ningún claim sin dato; sin FSD |
| R4 | Cumple: F2–F5 con ± u o intervalos; F1, T1 y T2 sin incertidumbre por ser señales o registros; T3 con valores por réplica (la incertidumbre de los agregados está en F3 y F4) |
| R5 | Cumple: C0 con la rama PRBS y las marcas M y m (F4); C1 con el FOPDT y la línea en 0 (F3) |
| R6 | Cumple: F4b muestra la frontera de L3 (la barra de B cruza m) |
| R7 | Cumple: C7 → C2 → E4 y C1 → C0 → C3 y C4 |
| R8 | Cumple: ningún display item del cuerpo es decorativo |
| R9 | Cumple: T1 y T2 en Métodos |
| R10 | Cumple en la estructura: la Discusión lista L1–L5 y S5 (texto en P8) |
| R11 | Cumple: F4 en el cuerpo con el estado real (PAR) |
| R12 | Cumple: v1, 2026-12-09, autor responsable |

- **Cobertura (R1):** todo claim activo tiene un ancla principal (sección 2). C4 se ancla en texto como no evaluable.
- **Datos (R2):** todas las figuras y tablas salen de datos de P6 con hash: `campana/resultados/*.json`, crudos, `campana/senales/` y la evaluación de C7 en la bitácora con `analisis_bloque_nl.py`. Sin FSD.
- **Incertidumbre (R4):** F2–F5 llevan ± u o intervalos; F1, T1, T2 y T3 están justificados.
- **Orden (R7):** C7 → C2 → E4 y C1 → C0 → C3 y C4, coherente con J2.5.
- **PAR y L medido (R11):** F4 en el cuerpo; L3 visible en F4b y discutido en Límites.
- **Límites (R10):** L1–L5 y S5 en la Discusión.

## Decisiones pendientes del autor

1. ~~Ancla principal de C0~~: **F4b** como ancla y **F4a** como panel de apoyo `[AUTOR, 2026-12-09]`. F4b grafica la cantidad que evalúa la regla (§5.3), con la incertidumbre de la diferencia pareada, y deja visible la frontera de L3. F4a sola podría inducir a leer «sostenido» en B (media 1.061 < M = 1.083) sin la incertidumbre que exige la regla; por eso no es el ancla.
2. ~~F5 (C3)~~: **cuerpo** `[AUTOR, 2026-12-09]`. Es pequeña y responde la motivación de P0.
3. ~~S-F1~~: **suplementario** `[AUTOR, 2026-12-09]`. Es la base de una hipótesis posterior y no ancla ningún claim.
4. **Formato del suplementario y de los datos** `[pendiente: al elegir revista]`. Propuesta: figuras y tablas suplementarias como material suplementario de la editorial (o anexo, si la revista no lo admite); CSV crudos con SHA-256, scripts congelados, JSON de resultados y P5 con su historial en un repositorio con DOI (p. ej., Zenodo), anónimo si la revisión es doble ciego. Qué se publica lo deciden el autor y los coautores.

## Historial

| Versión | Fecha | Cambio | Motivo |
| --- | --- | --- | --- |
| v1.1 (renombre) | 2026-12-09 | El manuscrito pasa a `manuscrito/Paper_Loreto_Baima.tex` (antes `manuscrito.tex`); sin otros cambios | Decisión del autor |
| **v1.5** | 2026-12-10 | Estructura aprobada por el autor: (1) Tablas S2 y S3 (parámetros de los modelos) pasan al cuerpo como Tablas 4 y 5, en la nueva §3.2 «Identified models (E1)», con la Fig. de C3; (2) Tabla 1 con los claims de la extensión (H1x, A1x, E3x, E4x) y V5x; (3) Fig. 1 con los pasos (8) y (9) de la extensión; (4) §3.1 y §3.2 anteriores fusionadas en «Premises of the comparison»; E2 integrado en la subsección de H1; (5) nueva §3.5 para los resultados de la extensión, vacía hasta tener datos. Suplementario: S1 chequeo diario, S2 desfases y balance, S3 cronología del preregistro | Decisión del autor del 2026-12-10; extensión P5-X |
| v1.4c | 2026-12-09 | Ajustes pedidos por el autor: color restaurado en las barras con tramas finas; marcas de las máscaras más delgadas y figura de señales más baja; etiquetas del cociente sobre el eje, sin cruzar líneas; caja «Each run» separada de la llave; figuras incluidas a su tamaño final (8.5 cm), sin escalar al ancho de texto | Comentarios del autor |
| v1.4b | 2026-12-09 | Presentación, por comentarios del autor: figuras legibles en escala de grises (tramas y estilos de línea); señales en paneles separados y máscaras por colector; ganancia y cociente apilados en vertical; desenlace de H1 y A1 en el eje y; diagrama con pasos numerados y propósito de cada paso; cajas del esquema del banco separadas. Sin cambios de datos, anclas ni numeración | Comentarios del autor del 2026-12-09 |
| **v1.4** | 2026-12-09 | Retorno **RED** desde P8: (1) diagrama de flujo de la metodología (TikZ, una columna, con fechas) como Fig. 1 al inicio de Métodos; (2) tabla de claims como Tabla 1 en §2.5; (3) etiquetas para el lector: C0 → H1, C1 → A1, C2 → A2, C7 → A3, C3 → E1, C4 → E2, sin códigos L#/S5/PA# ni de corridas en la prosa; (4) etiqueta del panel F4b sin «L3». Numeración del PDF: Fig. 1 método, 2 banco, 3 señales, 4 no linealidad, 5 referencia y A1, 6 H1, 7 series, 8 capacidades; Tabla 1 claims, 2 log, 3 paridad, 4 RMSE_H. Anclas y datos sin cambios | Decisión del autor: el lector debe entender la metodología y las etiquetas sin conocer el proceso interno |
| **v1.3** | 2026-12-09 | Retorno **RED** desde P8: esquema del banco (circuito hidráulico y capa de medición, con $Q_i = s_i R_i I_i^2$) como Fig. 1 en Métodos. Sostiene las premisas S4 (etapas en serie, ec. 2) y S1 (potencia medida) y el contexto X5; R8 de P7 pide que todo ítem del cuerpo sostenga un C#: aquí sostiene premisas y contexto, no un claim de resultado, y se declara. Adaptado de la idea del esquema del artículo anterior del autor, con otro estilo; ese artículo no está publicado y no se cita | Decisión del autor: el esquema es importante para el lector |
| **v1.2** | 2026-12-09 | Retorno **RED** desde P8: S-F1 pasa al cuerpo como F6 (archivo `figuras/F6_series`), en Resultados §3.4 después de F4, como ancla secundaria de C0, C1 y E4; descripción solo con hechos y la explicación del sesgo sigue como hipótesis (I4) en la Discusión. Sin cambios en las anclas principales ni en los datos de P6. En el manuscrito, F6 queda numerada antes que F5 (orden de aparición) | Decisión del autor: el contraste medido frente a modelos es un resultado relevante para el lector |
| **v1.1** | 2026-12-09 | Suplementario dentro del manuscrito único (Tablas S1–S5, Fig. S1); nuevo S-T4 (cronología del preregistro). Sin cambios en anclas ni en el cuerpo | Decisión del autor: el suplementario debe acompañar la revisión de los coautores |
| **v1** | 2026-12-09 | Inventario final con archivos, verificación R1–R12 y manuscrito único (`manuscrito/Paper_Loreto_Baima.tex`). **F-set congelado** | Decisión del autor |
| v0.2 | 2026-12-09 | F5 en el cuerpo; S-F1 en suplementario; formato del suplementario y de los datos pendiente hasta elegir revista | Decisiones del autor |
| v0.1 | 2026-12-09 | Ancla de C0: F4b; F4a como apoyo | Decisión del autor |
| v0 | 2026-12-09 | Borrador del F-set: esqueleto, matriz de anclas, fichas de F1–F5 y T1–T3, suplementario e integridad | Inicio de P7 tras el retorno PAR (C-set v1.8, J2.5) |
