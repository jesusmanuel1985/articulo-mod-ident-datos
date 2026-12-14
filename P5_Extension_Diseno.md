# P5-X — Diseño de la extensión: más realizaciones de nubes (Estudio 1, segundo bloque)

Entrada: P5 v1.11 (`P5_Diseno.md`, congelado el 2026-12-09), modelos congelados del 2026-12-03 (`campana/modelos/estimacion.json`), resultados de P6 del Estudio 1 (`campana/resultados/`), C-set v1.8.
Metodología: `Metodologia-desarrollo-de-articulo-cientifico.md`, sección P5. **Modo A**: el diseño se congela antes de adquirir.

**Estado: v1.2 CONGELADA — 2026-12-14** (v1.2: VD réplica 1, intento 1, INV que no consume N, desviación 6, y reintento de las lecturas Modbus del lazo, §8; congelada antes del intento 2 de VD. v1.1, congelada el 2026-12-10 y archivada en `P5_Extension_Diseno_v1.1.md`: la octava máscara se llama L, no K). **Autor responsable: Jesús García.** Congelada antes de generar las máscaras D–J y L y antes de adquirir cualquier dato de la extensión. Cualquier cambio posterior exige una versión nueva fechada antes de la corrida afectada. **Ningún dato de la extensión puede adquirirse bajo una versión posterior a su fecha de aprobación (R10).**

---

## 0. Por qué existe esta extensión y qué no cambia

- **Motivo.** En el Estudio 1, H1 (no inferioridad del modelo identificado con caudal suave) quedó sostenido con la máscara C y no concluyente con la B, a 0.02 °C del margen: resultado PAR (C-set v1.8, L3 medido). B y C son dos realizaciones del mismo procedimiento de nubes, así que el resultado no dice si la no inferioridad se cumple en promedio sobre las nubes que ese procedimiento produce. Es la pregunta que un revisor haría ante la máscara B.
- **Restricción práctica** `[AUTOR, 2026-12-09]`: el banco debe desarmarse en menos de un mes. Rearmado, su dinámica cambiaría y los modelos congelados ya no le corresponderían. Esta extensión es la última oportunidad de usar esos modelos.
- **Qué no cambia.** El Estudio 1 queda tal cual: sus datos, sus reglas y sus desenlaces (H1 PAR, A1 y A3 sostenidos, E1 sostenido, E2 no evaluable). Los datos de la extensión **no se mezclan** con los de B y C en el análisis principal ni se usan para reevaluar H1 del Estudio 1.
- **Declaración.** Es un diseño posterior al Estudio 1, motivado por su resultado en la máscara B. Se informa así en el artículo, como un segundo bloque de resultados con su propio diseño congelado.

## 1. Pregunta y claims

**Pregunta.** Sobre las nubes que produce el procedimiento de máscaras del Estudio 1, ¿el modelo bilineal identificado con el comando suave predice T4 a 1000 s, en promedio, con un error no mayor que el margen de no inferioridad respecto del mismo modelo identificado con PRBS?

| ID | Enunciado | Estatus | Regla (detalle en §5) |
| --- | --- | --- | --- |
| **H1x** | Promediando sobre máscaras nuevas del mismo procedimiento, el exceso de error del modelo suave sobre el margen, e_k = d_k − m_k, es menor o igual que 0 | Confirmatorio | Límite superior unilateral al 95 % de la media de e_k ≤ 0 → sostenido; límite inferior unilateral al 95 % > 0 → refutado; en otro caso, no concluyente |
| **V5x** | Compuerta: el modelo de referencia (bilineal-PRBS) predice bien en las máscaras nuevas | Compuerta | Media de RMSE_H del PRBS < media de la persistencia y media de FIT_H ≥ 50 % |
| **A1x** | El bilineal-PRBS predice con menor error que el FOPDT-PRBS, en promedio sobre las máscaras nuevas | Confirmatorio (secundario) | Límite superior unilateral al 95 % de la media de d1_k < 0 → sostenido; límite inferior ≥ 0 → refutado; en otro caso, no concluyente |
| **E3x** | El exceso e_k crece con la fracción del tiempo en que la máscara tiene las cuatro resistencias encendidas (hipótesis I5 del Estudio 1, planteada después de sus datos) | Exploratorio | Correlación de Spearman entre e_k y esa fracción, con su intervalo; se informa sin umbral de decisión |
| **E4x** | El modelo suave subestima T4 en las máscaras nuevas (hipótesis I4 del Estudio 1) | Exploratorio | Media del error medio del modelo suave sobre las máscaras, con su intervalo; se informa sin umbral de decisión |

Notas:
- d_k = RMSE_H(suave) − RMSE_H(PRBS) y d1_k = RMSE_H(PRBS) − RMSE_H(FOPDT) en la máscara k, con una corrida por máscara.
- m_k = M_k − R_p,k, con M_k = máx(1.5·R_p,k, R_p,k + 0.5 °C), el mismo margen del Estudio 1 calculado en cada máscara. Si R_p,k < 1 °C, m_k = 0.5 °C. Trabajar con e_k = d_k − m_k mantiene la regla correcta aunque alguna máscara tenga R_p,k ≥ 1 °C.
- E3x y E4x ponen a prueba, con datos nuevos, las dos hipótesis posteriores del Estudio 1. Siguen siendo exploratorias porque una correlación entre 8 máscaras no aísla la causa.

## 2. Qué se mantiene del Estudio 1

| Elemento | Valor |
| --- | --- |
| Modelos | Bilineal-suave, bilineal-PRBS y FOPDT-PRBS congelados el 2026-12-03 (`estimacion.json`, SHA-256 `d0299c04…3612b`), sin reajuste |
| Comando de caudal | `comando_V.csv` (secuencia PI registrada), en lazo abierto, igual que VB y VC |
| Índice | RMSE_H a H = 1000 s (455 pasos, 1001 s), desde t = 899.8 s hasta el final menos H, con las exclusiones y los instantes válidos de E1–E5 (`evaluar_v5.py`) |
| Inicialización | Bilineal desde las T medidas en t, corregidas por b_i; FOPDT simulado desde el reposo (300 L/h, Q = 0) y anclado a T4(t) |
| Protocolo | Reposo a 300 L/h con todo apagado hasta pendiente de T4 < 0.05 °C/min (300 s); transitorio de 900 s descartado; compuertas V1–V4; chequeo diario de corriente antes de la primera corrida del día; ventana horaria 07:30–18:00 |
| Banco | Cableado de la v1.10 (una resistencia por circuito), perillas sin tocar, hidráulica sin cambios |
| Reintentos | N = 1 por corrida planificada; un corte externo identificado no consume N (máx. 3) |

## 3. Máscaras nuevas

- **Ocho máscaras, D a J y L** (se omite la letra K, ya usada por la máscara del chequeo diario de corriente, `mascara_K.csv`), generadas con el mismo procedimiento que A, B y C (`campana/generar_senales.py`: permanencias aleatorias de 300–900 s por colector, colectores independientes, al menos 6 transiciones por colector en 6000 s, 10 s mínimos entre transiciones de colectores distintos).
- **Semillas fijadas antes de generar**: SEMILLA_BASE + 10 a + 17 (20261114 a 20261121) para D, E, F, G, H, I, J y L, en ese orden. Las semillas +6 a +9 quedan sin usar para evitar cualquier coincidencia con las de la estimación (20261111, 20261112). Si una semilla no da al menos 6 transiciones por colector, se usa la siguiente libre (+18, +19…) y se declara.
- Las máscaras se generan y se archivan con su hash **antes** de la primera corrida. Generarlas no es adquirir datos: son parte del diseño, y sus propiedades (por ejemplo, la fracción del tiempo con las cuatro encendidas) se registran antes de correr, porque E3x las usa.
- B y C no se vuelven a correr.

## 4. Matriz y calendario

| Elemento | Valor |
| --- | --- |
| Corridas | 8 corridas de validación, una por máscara: VD, VE, VF, VG, VH, VI, VJ y VL, réplica 1 |
| Duración | 6000 s más reposo (≈ 1 h 50 min por corrida) |
| Por día | Chequeo diario de corriente y hasta 3 corridas dentro de 07:30–18:00 |
| Días | No necesariamente consecutivos `[AUTOR, 2026-12-10]`. Inicio: **lunes 14-12-2026**. Ventana de **14 días**: todas las corridas, incluidos los reintentos, entre el 14-12-2026 y el **27-12-2026**. Límite absoluto: el banco se desarma desde el **11-01-2027** `[AUTOR, 2026-12-10]`; una corrida entre el 28-12-2026 y el 10-01-2027 solo es admisible como reintento por corte externo y se declara como desviación |
| Orden | Sorteado antes de la primera corrida con la semilla SEMILLA_BASE + 30 (20261134) y registrado en la bitácora; así ninguna máscara queda ligada a un día o una hora |
| V3 | Temperatura ambiente media de cada corrida dentro de ± 5 °C de la media de las corridas de identificación (23.94 °C), es decir, entre ≈ 18.9 y 28.9 °C. En días calurosos, correr de mañana |

**Si no se completan las 8 máscaras antes del desarme.** Con 5 a 7 máscaras válidas, H1x se evalúa con la misma regla y los grados de libertad que correspondan (n − 1). Con menos de 5, H1x no se evalúa y las máscaras se informan solo de forma descriptiva. Esta regla se fija ahora para que el número final de corridas no dependa de los resultados.

## 5. Análisis y reglas de decisión

**Por máscara k.** RMSE_H de los tres modelos y de la persistencia; FIT_H del PRBS; d_k, m_k, e_k y d1_k; error medio de cada modelo; fracción del tiempo con las cuatro encendidas y s(T4).

**Incertidumbre de la media sobre máscaras.** Con n máscaras válidas:
- u_A = s_e/√n, con s_e la desviación estándar muestral de e_k. Recoge a la vez la variación entre nubes y el ruido entre corridas, porque cada máscara se corre una sola vez.
- u_B como en el Estudio 1, con las medias sobre máscaras: u_B = |ē_s/R_s − ē_p/R_p|·u_T, u_T = 0.15/√3 °C.
- u_comb = √(u_A² + u_B²).
- Factor unilateral al 95 %: t = t_{0.95, n−1} (1.895 para n = 8).

**H1x.** Con ē = media de e_k:
- **Sostenido** si ē + t·u_comb ≤ 0.
- **Refutado** si ē − t·u_comb > 0.
- **No concluyente** en otro caso.

Se informa además cuántas máscaras cumplen e_k ≤ 0 (descriptivo, sin regla).

**V5x.** Si la media de RMSE_H del PRBS no es menor que la de la persistencia, o la media de FIT_H es menor que 50 %, la referencia no es válida para la extensión: H1x y A1x se declaran no evaluables. No se reidentifica (el banco no admite repetir la identificación en el plazo).

**A1x.** Igual que H1x con d1_k y el umbral 0: sostenido si la media + t·u_comb < 0; refutado si la media − t·u_comb ≥ 0; si no, no concluyente.

**E3x y E4x.** Correlación de Spearman con su intervalo por bootstrap (2000 remuestreos, semilla SEMILLA_BASE + 31) y media del error medio del modelo suave con su intervalo t. Sin umbral.

**Análisis de sensibilidad, declarado y secundario.** H1x repetido con las 10 máscaras (D a J y L, más B y C, estas con la media de sus tres réplicas). No cambia el desenlace principal; se informa para mostrar si incluir B y C altera la conclusión.

**Qué podría esperarse (orientativo, no es parte de la regla).** Con B y C, la variación entre máscaras de d parece de ≈ 0.13 °C, estimada con solo dos máscaras. Con 8 máscaras, t·u_A ≈ 1.895·0.13/√8 ≈ 0.09 °C: la extensión sostendría H1x si el exceso medio queda por debajo de ≈ −0.09 °C, es decir, si d medio queda bajo ≈ 0.41 °C.

## 6. Código y orden de las operaciones

1. Congelar este diseño (versión fechada, hash en `estado.json`).
2. Generar las máscaras D–J y L con las semillas de §3; archivar los CSV y el manifiesto con hashes; registrar sus propiedades.
3. Sortear el orden de las corridas (§4) y registrarlo.
4. En `banco-control-identificacion` (rama `campana-identificacion-p5`): agregar las corridas VD–VJ y VL a `CORRIDAS` de `campana_p5.py` con `comando_V.csv` y su máscara; `VERSION_P5` pasa a la versión de la extensión. Commit antes de la primera corrida.
5. Escribir `campana/evaluar_extension.py`, que reutiliza sin cambios `estimar_modelos.py`, `evaluar_v5.py` y `evaluar_c0_c1.py`. Probarlo **solo con las corridas de validación del Estudio 1** (VB y VC, ya analizadas) y fijar su SHA-256 antes de leer cualquier corrida de la extensión.
6. Correr la campaña; validez de cada corrida con las mismas compuertas; bitácora.
7. Correr el script una sola vez sobre las máscaras D–J y L.

## 7. En el artículo

- Un segundo bloque de resultados, después del Estudio 1, titulado como extensión con más realizaciones de nubes.
- Métodos: una subsección corta que remite al protocolo del Estudio 1 y describe solo lo nuevo (máscaras, una corrida por máscara, regla sobre la media).
- Fecha de congelación de este diseño frente a la de la primera corrida de la extensión, en la tabla de cronología del preregistro (Tabla S5).
- La declaración de que la extensión se diseñó después de ver el resultado de la máscara B.

## 8. Interrupciones y desviaciones durante la campaña

### 8.1 VD réplica 1, intento 1 (2026-12-14): INV; no consume N (desviación 6) `[AUTOR, 2026-12-14]`

Lanzada a las 11:48 con la K réplica 12 vigente, después de VG. Tramo desde las 11:54:28. A las 12:22:18 (t = 1670 s de 6000) falló la lectura de T inlet por Modbus en el LOGO 192.168.0.250 (`ModbusIOException` en `inlet_temperature()`); `main_control_rec.py` no tenía manejo de errores en esa lectura y detuvo la corrida con la rutina de apagado. El servidor de caudal registró un error Modbus a las 12:22:25 y se recuperó solo. Estaban encendidas R2 y R4, con corrientes estables hasta la última muestra.

**El banco no perdió la alimentación** (relato del autor): no se cumple la condición 1 de §7.1 de P5, así que no es un corte externo. La regla escrita lo deja como INV común, que consume N. **Decisión del autor: no consume N** (desviación 6). Motivo: la causa es una falla de comunicación de la adquisición, no del proceso ni de la máscara, y los datos del intento no se analizan (ninguna métrica ni estimación), así que repetirla no permite elegir un resultado. Se informa en el artículo junto con la desviación 5.

**Corrección técnica antes del intento 2** (banco, `main_control_rec.py`): las lecturas Modbus del lazo (T inlet, corrientes y estados de bomba, resistencias y válvula solenoide) pasan por `leer_modbus()`, que ante un fallo registra un aviso, reconecta el cliente y reintenta hasta 3 veces, sin iniciar un reintento pasados 10 s desde el primer fallo; si no se recupera, la corrida se detiene como antes. Los segundos perdidos quedan como hueco en el muestreo y los controla V1. No cambia la matriz, N, las compuertas ni el análisis.

**Estado de VD réplica 1:** intento 1 INV sin consumir N. El intento 2 conserva el reintento (N = 1). Si es INV por un corte externo, se aplica §7.1; si es INV común, consume N y queda un último intento.

## Decisiones pendientes del autor

1. ~~Fechas~~: inicio el 14-12-2026, ventana hasta el 27-12-2026, desarme desde el 11-01-2027 `[AUTOR, 2026-12-10]`.
2. ~~Regla principal~~: H1x sobre e_k con límite unilateral al 95 %, B y C fuera del análisis principal y análisis de las 10 máscaras como sensibilidad `[AUTOR, 2026-12-10: confirmado]`.
3. ~~Exploratorios~~: E3x y E4x `[AUTOR, 2026-12-10: confirmados]`.

## Historial

| Versión | Fecha | Cambio | Motivo |
| --- | --- | --- | --- |
| **v1.2** | 2026-12-14 | VD réplica 1, intento 1, INV por falla de comunicación Modbus con el banco energizado: **no consume N** (desviación 6, §8.1); reintento acotado de las lecturas Modbus del lazo en `main_control_rec.py`; `VERSION_P5 = "Xv1.2"`. Datos de la extensión adquiridos antes: K r12, VG r1 (válida) y VD r1 intento 1 (INV, no analizada). **P5-X congelada** | Detención de VD r1 por `ModbusIOException` en la lectura de T inlet; decisión del autor |
| **v1.1** | 2026-12-10 | La octava máscara y su corrida pasan de K/VK a **L/VL**: `mascara_K.csv` ya existe (chequeo diario de corriente) y el script de generación se negó a sobrescribirla. Corrección de nombre, sin datos adquiridos y sin cambios de semillas, reglas ni número de máscaras. **P5-X congelada** | Detectado al generar las máscaras |
| **v1** | 2026-12-10 | Regla principal, E3x y E4x confirmados; fechas fijadas (inicio 14-12-2026, ventana hasta 27-12-2026, desarme desde 11-01-2027). **P5-X congelada** | Decisiones del autor del 2026-12-10 |
| v0 | 2026-12-10 | Borrador: pregunta, claims H1x, V5x, A1x, E3x y E4x; 8 máscaras nuevas con semillas fijadas; una corrida por máscara; días no consecutivos dentro de 14 días; regla para menos de 8 máscaras; análisis de sensibilidad con B y C | Resultado PAR de H1 en el Estudio 1 y desarme del banco en menos de un mes; decisiones del autor del 2026-12-10 |
