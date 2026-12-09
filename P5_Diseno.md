# P5 — Diseño de experimento · Banco de emulación termosolar (Tesis Loreto Baima)

Entrada: E-set v1.1 (`P4_Evidencia.md`), J2.2 (`P3_Jerarquia.md`), C-set v1.6 (`P2_Claims.md`), H0 v1.1 y campaña base (`P0_H0_Tesis_Loreto.md`).
Metodología: `Metodologia-desarrollo-de-articulo-cientifico.md`, sección P5. **Modo A** (campaña principal).

**Estado: v1.11 CONGELADA — 2026-12-09. Reemplaza a la v1.10 (congelada el 2026-12-06, archivada en `P5_Diseno_v1.10.md`). Precisa cómo se agrega y aplica V5 (§4.1, §5.3, §8); no cambia umbrales, modelos, matriz de corridas ni datos. Se congeló con la adquisición de la validación cerrada y antes de calcular cualquier métrica sobre ella. La v1.10 reemplazó a la v1.9 (archivada en `P5_Diseno_v1.9.md`): cambió la alimentación eléctrica de las resistencias (§1.1), exigió K tras cualquier cambio en el cableado de potencia (§2.1) y declaró la desviación 5 (VB réplica 1, intento 2, no consume N; §7.3, §8). Versiones anteriores en `P5_Diseno_v1.9.md`, `P5_Diseno_v1.8.md`, `P5_Diseno_v1.7.md`, `P5_Diseno_v1.6.md`, `P5_Diseno_v1.5.md`, `P5_Diseno_v1.4.md`, `P5_Diseno_v1.3.md`, `P5_Diseno_v1.2.md`, `P5_Diseno_v1.1.md` y `P5_Diseno_v1.md`. Autor responsable: Jesús García.** Cualquier cambio posterior exige una nueva versión fechada antes de la corrida afectada; tras una corrida INV solo se admiten los cambios que permite la sección P5 de la metodología. **Ningún dato de la campaña puede adquirirse bajo una versión posterior a su fecha de aprobación (R10).** Las corridas P y PS son piloto: se rotulan como tales y no entran al E-set. K verifica, al inicio de cada día de campaña, la calibración de corriente en la que se apoya E8 y sí entra.

---

## 0. Máscaras de potencia y conflicto con la campaña base de P0

**Qué es una máscara de potencia.** Es la secuencia de encendido y apagado (0 ↔ 100 %) de cada una de las 4 resistencias durante una corrida: el patrón de nubes. Se guarda como un archivo con, para cada panel, los instantes de cambio. **A** se usa en las dos identificaciones; **B** y **C**, distintas entre sí y de A, en la validación.

**Conflicto con P0** — resuelto `[AUTOR, 2026-11-04]`

La tabla de campaña de P0 asigna **potencia PRBS 0/100 % por panel** a la rama de referencia y **máscara de nubes A** a la rama suave. En P4 se aceptó PA1: *misma máscara de nubes durante la identificación de ambas ramas*. Si las ramas reciben potencias distintas, la comparación mezcla dos diferencias (caudal y potencia) y C0 no aísla el efecto de la excitación de caudal.

**Decisión:** ambas ramas de identificación usan **la misma secuencia binaria de potencia (máscara A)**, reproducida desde el mismo archivo. Solo cambia el comando de caudal (suave frente a PRBS). La máscara A debe tener suficientes transiciones por panel para identificar las ganancias de potencia (ver §2.3).

---

## 1. Instrumentación y cadena de adquisición

| Elemento | Especificación | Fuente |
| --- | --- | --- |
| Plataforma | Banco de 4 colectores FP3.0E en serie (lab. FCI, UACh), ≈ 9.5 L de inventario; PLC LOGO!8; Raspberry Pi + tarjeta RTD | P0 |
| Variables manipuladas | Comando de caudal 200–400 L/h (lazo interno de caudal del banco); estado de las 4 resistencias 0/100 % | P0 |
| Variables medidas | T0–T4 con PT100 clase A; caudal (Flow3) con resolución 23.47 L/h; estado de resistencias (HR1–HR4); corriente de cada resistencia (§1.1); T ambiente (sensor existente: se registra para comparar condiciones entre corridas, E9 y V3) `[AUTOR, 2026-11-04]`; **desde la v1.8 es entrada medida del bilineal, no del FOPDT** (§5.0) `[AUTOR, 2026-12-03]` | P0 |
| Incertidumbre estática | PT100: ±0.15 °C; caudal: ≈ 1 % y resolución 23.47 L/h; potencia: ver §1.1 `[AUTOR, 2026-11-25]`. Multímetro **UNI-T UT89X** para R en frío (resolución 0.1 Ω); pinza **ANENG ST181** (no true RMS, resolución 0.01 A) solo para comparaciones relativas | P0, P4 |
| Muestreo | Ts ≈ 2.2 s (fs ≈ 0.45 Hz) | P0 |
| Nyquist (R6) | Canal caudal→T4: τ ≈ 233 s, t0 ≈ 62 s → ancho de banda ≈ 1/(2π·233) ≈ 0.0007 Hz. fs supera ese ancho de banda más de 600 veces | P0 |
| Filtro anti-aliasing | No aplica (dinámica mucho más lenta que fs); sin filtro en la tarjeta RTD, según el autor `[AUTOR, 2026-11-04]` | — |
| Conversión A/D | No se exige en bits: se declara la **resolución efectiva** observada en datos existentes del banco (menor salto de T y de caudal) | Datos de otros proyectos (solo lectura) |
| Almacenamiento | Datos crudos sin filtrar, un archivo por corrida con marca de tiempo, versión de P5 y rol de la corrida (piloto / identificación / validación / INV). CSV del sistema de adquisición actual (`run_18_Test_taken_at_…`) en `datos_campana/crudos/` `[AUTOR, 2026-11-04]` | — |

### 1.1 Potencia de las resistencias (E8) `[AUTOR, 2026-11-25]`

La potencia entra a los modelos medida en cada muestra, no como un valor nominal:

Q_i(t) = estado_i(t) · R_i · I_i(t)²

- **Por qué no un valor nominal.** Los reguladores de ángulo de fase siguen en el circuito: sin ellos, las 4 resistencias al 100 % sobrecargarían la red. La potencia de cada resistencia cae de 1.5–1.6 kW (sola) a 1.3–1.4 kW (las 4 encendidas) por la caída de tensión de la red, así que un P_nom constante erraría hasta en ≈ 19 %. Con corriente recortada, V·I es potencia aparente, y la pinza ANENG ST181 no es true RMS: no se usa para E8.
- **I_i(t):** transmisor de corriente (entrada AC 0–20 A, salida 0–10 V) con fuente de 24 V exclusiva y filtro RC (5.1 kΩ, 1000 µF, τ ≈ 5 s) hacia el LOGO. **Calibración vigente: 27-11-2026** `[AUTOR, 2026-11-27]`, contra los medidores DIN TYZHBOUL ZS-6035VAKW (los de R2 y R3 intercambiados desde el 25-11): I = (N − N0)/S, con S = 37.31 / 42.88 / 38.75 / 37.87 cuentas/A y N0 = 5.05 / 4.15 / 4.22 / 4.05 cuentas (R1 a R4); ajuste por mínimos cuadrados con el cero, la resistencia sola y las 4 encendidas; error RMS ≤ 0.044 A; linealidad ≤ 1.2 %. Datos: `diagnostico_corriente_cal_27-11.csv` y transcripción en `banco-control-identificacion` (commit `5b653b3`); resumen en `campana/calibracion_corriente_2026-11-27.csv`. Las sensibilidades difieren ≤ 1.9 % de la calibración del 24-11 (`C-digos-Sistema-de-Control/Diagnostico sensores corriente/CALIBRACION.md`, commit `1ab8ad0`): los transmisores son estables. Ruido en régimen σ ≤ 2.9 cuentas (≈ 0.08 A). El CSV de adquisición registra `Current sensor k` = N × 0.02, así que N se recupera sin cambiar el código. Válida solo con duty 0 o 100 % y con las perillas en su posición del 27-11.
- **Tensión de red.** Varía ≈ 4 % en menos de una hora (con todo apagado, 218–220 V a las 09:07 y 225–226 V a las 09:50 del 27-11) y la corriente la sigue. Por eso la validez de la calibración se comprueba contra los medidores DIN en el mismo momento (corrida K), no contra corrientes absolutas de otro día.
- **R_i:** resistencia en frío medida con el multímetro UNI-T UT89X el 2026-11-25 a 17.8 °C (resolución 0.1 Ω; puntas en corto 0 Ω): 17.2, 17.7, 17.6 y 17.6 Ω (R1 a R4; media de dos lecturas). Datos en `campana/resistencias_en_frio.csv`.
- **Retardo del filtro.** τ ≈ 5 s frente a ≈ 100 s de la dinámica térmica: despreciable. Multiplicar por estado_i anula la cola del filtro tras cada apagado.
- **Escala absoluta (límite L5).** Los medidores DIN no están certificados. Contraste de I²·R_i con sus kW: R1, R3 y R4 coinciden dentro de −4.5 % a +2.2 % (resolución del medidor, 0.1 kW). En el circuito de R2 los instrumentos discrepan, y la discrepancia sigue al circuito al intercambiar los medidores (`campana/pinza_R2_R3*.csv`): la corriente de R2 está entre 9.05 A (medidor) y 9.88 A (pinza), ≈ ±4.5 % en corriente y ≈ ±9 % en potencia. Un error de escala constante por resistencia lo absorbe la ganancia identificada g_i y es igual en todos los modelos, así que no afecta a C0, C1, C3 ni C7; solo a los valores absolutos de potencia que se informen.
- **Alimentación eléctrica** `[AUTOR, 2026-12-06: v1.10]`. Hasta la v1.9, las 4 resistencias se alimentaban desde dos circuitos del laboratorio con automático de 16 A: el circuito 1 con R1, R4, el LOGO y la bomba, y el circuito 2 con R2 y R3. Cada par encendido suma ≈ 17–18 A, sobre el nominal de 16 A (≈ 1.1·I_n), en la franja en que el automático dispara por calor tras minutos o decenas de minutos según su temperatura. Así ocurrieron las dos INV de VB réplica 1 (§7.2, §7.3): en ambas saltó el circuito 1 con R1 y R4 encendidas. Desde la v1.10, cada circuito lleva como máximo una resistencia:

  | Circuito | Automático | Carga | Corriente aprox. |
  |---|---|---|---|
  | 1 (laboratorio del banco) | 16 A | R1, LOGO y bomba | ≈ 10–12 A |
  | 2 (laboratorio del banco) | 16 A | R2 | ≈ 9 A |
  | Contiguo A | 16 A | R3 | ≈ 9.4 A |
  | Contiguo B | 16 A | R4 | ≈ 9.1 A |

  R3 y R4 se enchufan a tomacorrientes del laboratorio contiguo con extensiones de 2.5 mm² (mínimo 1.5 mm²) con tierra, desenrolladas, con enchufe y toma de 16 A: cada una toma toda su alimentación de alterna desde su extensión. El LOGO sigue comandando cada resistencia con su señal de continua al relé de estado sólido, y solo cambia el tomacorriente del que el relé recibe la alterna: el relé, el regulador de fase, el transmisor de corriente y el medidor DIN de cada resistencia siguen en su camino, así que la medición de potencia de §1.1 no cambia. R3 y R4 deben quedar en circuitos distintos: juntas suman ≈ 17.5 A. El laboratorio contiguo tiene su propio tablero, alimentado desde la acometida externa, independiente del tablero del banco `[AUTOR, 2026-12-06]`; no se verificó en qué fase están sus circuitos ni qué otras cargas alimentan. Si un circuito contiguo salta por una carga identificada del otro laboratorio, aplica §7.1 (corte externo). La tensión de R3 y R4 puede cambiar al pasar a otros circuitos, y su corriente con ella; Q_i se mide en cada muestra, así que no afecta a los modelos. La K posterior al recableado (§2.1) registra el cambio de corriente frente a K réplica 6 (referencia de IS e IP), que se informa.
- **Los medidores DIN** de R2 y R3 quedan intercambiados desde el 2026-11-25 (contraste de R2). No afecta a E8: los modelos usan la corriente de los transmisores, que no se movieron, y K compara cuentas del LOGO, no lecturas de los medidores. Ambos medidores leen lo mismo dentro de ≈ 1 % en cada circuito. Las lecturas de K y cualquier recalibración registran qué medidor está en cada circuito.

---

## 2. Protocolo de ejecución

### 2.1 Matriz de corridas

| Corrida | Rol | Comando de caudal | Potencia (binaria) | Duración | n |
| --- | --- | --- | --- | --- | --- |
| K | Verificación de la calibración de corriente (E8), al inicio de cada día de campaña `[AUTOR, 2026-11-27]` | Fijo 300 L/h | Apagadas 60 s; cada resistencia sola 60 s, con 60 s apagadas entre ellas; las 4 juntas 90 s; apagadas 60 s | 690 s más reposo | 1 por día |
| P | Piloto (no entra al E-set) | Prueba de las señales y del registro, más **dos repeticiones idénticas de un tramo de 2500 s de la PS réplica 1** (t = 1000–3500 s: comando que envió el PI y máscara PS en ese intervalo, distinta de A, B y C) `[AUTOR, 2026-11-27]` | Prueba | 2 × 2500 s (≈ 1.4 h) más reposo | 1 |
| IS | Identificación, rama suave | Señal suave (§2.2) | Máscara A | 6000 s | 1 |
| IP | Identificación, rama PRBS | PRBS de caudal (§2.2) | Máscara A (misma) | 6000 s | 1 |
| NL200, NL400, NL300 | No linealidad (C7, E10) `[AUTOR, 2026-11-04]`; en tres corridas desde la v1.7 `[AUTOR, 2026-12-01]` | Fijo en 200, 400 y 300 L/h, una corrida por caudal, en ese orden (sorteado) | Las 4 resistencias a la vez: 0 → 100 → 0 %, mesetas de 1200 s | 3 × 3600 s, cada una con su reposo | 1 cada una |
| PS | Registro de la secuencia PI (piloto, no entra al E-set) `[AUTOR, 2026-11-04]` | PI en lazo cerrado, salida limitada a 200–400 L/h; réplica 2 con consigna T4 = T inlet + 5.5 °C (T inlet: media de la ventana de reposo) `[AUTOR, 2026-11-27]` | Máscara PS (§2.3) | ≈ 7000 s | 2 (la 1 no apta para validación) |
| V1–V3 | Validación | Secuencia PI registrada en PS réplica 2 (t = 1000–7000 s), reproducida en lazo abierto | Máscara B | 6000 s | 3 |
| V4–V6 | Validación con 2.ª máscara `[AUTOR, 2026-11-03]` | La misma secuencia PI | Máscara C | 6000 s | 3 |

Subconjuntos declarados para la regla de desenlace "parcial": **las dos máscaras de validación, B y C**. La validación con 2 máscaras × 3 réplicas cambia la condición de prueba de H0: retorno PRE a P0, registrado.

**PS réplica 1 (2026-11-27), no apta para validación** `[AUTOR, 2026-11-27]`. Con consigna 31 °C, el PI pasó 46 % del tiempo en el mínimo de 200 L/h y nunca superó 300 L/h (T4 media 27.3 °C): con la máscara PS (≈ 2 resistencias encendidas en promedio) la consigna era inalcanzable. Su índice de calor medido es ≈ 1650 L/h·°C (ΔT ≈ 7.3 °C a ≈ 227 L/h), no los ≈ 3750 L/h·°C supuestos en §8. Con ese índice, un caudal medio de ≈ 300 L/h pide ΔT ≈ 5.5 °C, de ahí la consigna relativa de la réplica 2. La réplica 1 sí sirve para la piloto P, que solo exige entradas idénticas en sus dos repeticiones: `comando_P` y `mascara_P` salen de ella (`generar_senales.py`, con el hash del CSV de origen en el manifiesto).

La corrida NL recupera la corrida de no linealidad de P0, que había quedado fuera del C-set por un error de numeración (P0 la asignó a "premisa S1"; en P3 S1 pasó a ser la potencia). Ahora sostiene el claim C7 (retorno RTP a P2–P4, registrado). Las ganancias se calculan como ΔT4/ΔQ entre los promedios de los últimos 300 s de mesetas consecutivas; estimación, incertidumbre e intervalo del cociente en §5.5 `[AUTOR, 2026-11-30]`. Orden sorteado al generar las señales: 200 → 400 → 300 L/h (`manifiesto.json`).

**NL en tres corridas** `[AUTOR, 2026-12-01]`. Hasta la v1.6, NL era una sola corrida de 10800 s con los tres bloques seguidos. Desde la v1.7, cada bloque es una corrida propia (NL200, NL400 y NL300) con la misma secuencia de 3600 s: apagadas 1200 s, las 4 encendidas 1200 s, apagadas 1200 s. Cada bloque ya era autocontenido en el análisis (sus ventanas y su K_b solo usan datos del propio bloque, §5.5), así que **el plan de análisis no cambia**. El reposo previo a 300 L/h con todo apagado reemplaza al final del bloque anterior, y ambos caen dentro de los 900 s descartados. El motivo es la causa física de la INV de NL del 01-12 (ver abajo): una corrida de 3 h expone todo el ensayo a un corte de la red, y una de 1 h solo expone un bloque.

**NL intento 1 (2026-12-01): INV por corte externo** `[AUTOR, 2026-12-01]`. La corrida única de la v1.6 partió a las 11:32 y se cortó a las ≈ 12:59 (t_corrida ≈ 5250 s, en la meseta encendida de 400 L/h). Alguien conectó una herramienta eléctrica al mismo circuito del laboratorio con las 4 resistencias encendidas (≈ 4.9 kW, ≈ 22–23 A), y las protecciones cortaron la alimentación del banco. Faltan ventanas del bloque de 400 L/h y todo el de 300 L/h: INV por V4. Se descarta completa, sin calcular K ni el cociente. Por decisión del autor **no consume N** (§7, desviación declarada en §8). Detalle en `datos_campana/bitacora_campana.md`.

**Corrida K** `[AUTOR, 2026-11-27]`. Se corre al inicio de cada día de campaña en que se ejecute una corrida del E-set (NL, IS, IP, VB, VC). Repite la secuencia de la calibración dentro del script de campaña. A los 25 s de cada etapa con resistencias encendidas, el script avisa en pantalla y el operador lee en voz alta V, A y kW de los medidores DIN encendidos; la grabación se transcribe junto al CSV. Para cada resistencia se calcula la corriente del transmisor (media desde los 25 s de la etapa, con la calibración vigente) en su etapa sola y en la etapa con las 4 encendidas, y se compara con la corriente del medidor DIN leída en esa misma etapa. **Criterio:** las 8 comparaciones dentro de **5 %**. Si alguna lo supera, se recalibra ese día (procedimiento de `CALIBRACION.md` §9, script `diagnostico_sensores_corriente.py`) y se repite K; ninguna corrida del E-set se ejecuta ese día hasta que K cumpla. **K se repite tras cualquier cambio en el cableado de potencia** (alimentación, reguladores, transmisores o medidores), aunque ya se haya corrido ese día, y ninguna corrida del E-set se ejecuta con el cableado nuevo hasta que esa K cumpla `[AUTOR, 2026-12-06: v1.10]`. K se rotula con réplica correlativa (3, 4, …) y se corre antes de la primera corrida del E-set del día, a cualquier hora dentro de la ventana de §2.4, porque su criterio no depende de T inlet ni de T ambiente.

### 2.2 Señales de caudal

| Señal | Diseño | Por qué |
| --- | --- | --- |
| Suave (IS) | Niveles aleatorios en {200, 250, 300, 350, 400} L/h, unidos por rampas a **1.8 L/h·s** (margen bajo el tope de 2 L/h·s), con permanencias aleatorias de 300–900 s; cada salto entre niveles consecutivos ≥ 100 L/h | Cubre el mismo rango que la PRBS (PA1); permanencias del orden de τ–4τ para excitar la dinámica dominante |
| PRBS (IP) | Dos niveles 200 / 400 L/h, registro de 6 bits (63 bits), reloj de 90 s → periodo de 5670 s, repetido periódicamente hasta completar 6000 s (PA6), a la tasa del hardware (≈ 38 L/h·s) | Reloj ≈ 0.4 τ: concentra energía en la banda de la dinámica dominante; mismo rango que la suave |

Ambas señales se generan antes de la campaña con un script con semilla fija, que además verifica tasa, amplitud y tope (C2) y archiva los archivos de comando y de máscaras. El comando nunca supera 400 L/h (evita el windup de la válvula). El script se escribe tras congelar P5.

### 2.3 Máscaras de potencia

- **A (identificación, ambas ramas):** secuencia binaria por panel con permanencias aleatorias de 300–900 s, al menos **6** transiciones por panel en 6000 s `[AUTOR, 2026-11-04]`, paneles no sincronizados.
- **B (validación):** distinta de A, generada igual con otra semilla `[AUTOR, 2026-11-04]`.
- **C (validación):** distinta de A y de B, generada igual con una tercera semilla.
- **PS (registro de la secuencia PI):** distinta de A, B y C, generada igual con una cuarta semilla, para ≈ 7000 s.
- **Por qué no se reutiliza la nube actual:** la tabla `fast_cloud_data` de `main_control_rec.py` dura ≈ 1190 s y no es binaria. El script exporta cada máscara en ese mismo formato [t, p1, p2, p3, p4], con dos filas por transición separadas por un intervalo mínimo (la interpolación lineal del código no debe crear rampas) y cubriendo toda la corrida.

### 2.4 Secuencia y reposo

- **Orden:** K, PS réplica 1 y P, en ese orden (después, K al inicio de cada día de campaña, §2.1), porque el comando de P es un tramo de la PS réplica 1. P termina y n_rep queda fijado antes de IS e IP. La PS réplica 2 se corre cualquier día antes de la primera validación. IS e IP el mismo día, una a continuación de la otra, en orden sorteado y registrado. Validación en los días siguientes, consecutivos, **alternando el orden de las máscaras** para que ni el día ni la hora coincidan con una máscara: día 1 B y luego C; día 2 C y luego B; día 3 B y luego C (con n_rep = 5, día 4 C y B; día 5 B y C). NL200, NL400 y NL300 el mismo día, en ese orden, tras K `[AUTOR, 2026-12-01]`; si una parte es INV o se interrumpe, se repite solo esa parte, de preferencia el mismo día, y si queda en otro día se informa (u(R) de §5.5 no incluye la variación entre días).
- **Horario** `[AUTOR, 2026-12-01]`: **ventana de 07:30 a 18:00**. Toda corrida del E-set, con su reposo, se desarrolla dentro de esa ventana. El operador elige el momento de lanzarla según el uso del laboratorio, buscando los periodos en que otras personas usan menos la red eléctrica (en general, antes de las 09:00 y hacia las 16–17 h), y anota la hora en la bitácora.
  - **Por qué deja de haber turnos fijos.** La v1 fijó turnos a las 09:00 y a las 11:30 (± 30 min). El banco comparte el circuito eléctrico del laboratorio, que queda al límite con 3 o 4 resistencias encendidas, y el laboratorio no puede reservarse en exclusiva. Esos turnos coinciden con la llegada de otros usuarios (desde las 09:00), y así ocurrió la INV de NL del 01-12. Tiempo con 3 y con 4 resistencias encendidas por máscara: A 1418 y 246 s; B 1384 y 764 s; C 1311 y 120 s; cada parte de NL, 1200 s con las 4.
  - **Qué cubrían los turnos y cómo se cubre ahora.** (i) Que IS e IP partieran en condiciones parecidas: antes de las 09:00 T inlet subía ≈ 1 °C en ≈ 1.5 h (16.6 → 17.6 °C el 3-nov), lo que podía agotar la tolerancia de T0 entre IS e IP. Ahora IS e IP se corren una a continuación de la otra, y la compuerta V3 (sin cambios: T0 ≤ 1 °C y T ambiente ≤ 3 °C entre IS e IP; validación dentro de ± 5 °C) sigue convirtiendo en INV cualquier diferencia mayor. En las K del 01-12, T inlet varió 20.46 → 20.74 °C entre las 07:50 y las 11:32. (ii) Que la hora no se confundiera con la máscara: lo cubre la alternancia del orden de B y C entre días. T ambiente sube ≈ 2 °C entre las 08:00 y las 15:00.
- **Reposo y transitorio** `[AUTOR, 2026-12-06: v1.9]`: antes de cada corrida, banco a 300 L/h con **todas las resistencias apagadas** hasta que la pendiente de T4, ajustada por mínimos cuadrados sobre los últimos 300 s, tenga valor absoluto < 0.05 °C/min. La derivada muestra a muestra no se usa porque el ruido del sensor la vuelve inservible. La corrida parte en forma automática al cumplirse el criterio. En PS, el PI se mantiene en 300 L/h durante el reposo para arrancar sin salto; luego su salida se limita a 200–400 L/h con anti-windup. Los primeros **900 s** (≈ 4τ) de cada corrida se descartan en el análisis.
- **Paso del reposo al comando:** el caudal pasa de 300 L/h al primer valor del archivo en t = 0, lo que puede ser un escalón (en IS, 300 → 250 L/h). Desde la v1.9 la potencia también pasa en t = 0 de todo apagado al primer estado de la máscara (en B, a las 4 encendidas). Ambos escalones caen dentro de los 900 s descartados y C2 se verifica sobre el archivo de comando.
- **Por qué el reposo pasa a todo apagado (v1.9)** `[AUTOR, 2026-12-06]`. Hasta la v1.8, el reposo se hacía con las resistencias en el estado inicial de la máscara. La máscara B empieza con las 4 encendidas durante 350 s, así que en VB el banco quedaba con las 4 encendidas durante todo el reposo (≈ 9 min) más esos 350 s: ≈ 15 min seguidos a ≈ 34 A, más que los 1200 s de cada parte de NL y con el disyuntor ya caliente por las K del día. El 06-12 la protección del laboratorio saltó a los 580 s del tramo, sin carga externa (§7.2). Con el reposo apagado, el tramo más largo con las 4 encendidas en la validación es el de B al inicio (350 s); el resto, ≤ 220 s. El reposo apagado ya era el de K y NL, cuyas máscaras empiezan apagadas.
  - **Efecto sobre la comparación.** IS e IP (v1.7) se corrieron con el reposo de la v1.8 (R4 encendida, estado inicial de la máscara A); VB y VC se corren con el reposo apagado. La diferencia solo afecta el estado térmico en t = 0 y su transitorio, que cae en los 900 s descartados: la constante de tiempo más larga de los modelos congelados es la del canal de caudal del FOPDT (τ = 107 s), y 900 s son más de 8τ. El bilineal se inicializa con las temperaturas medidas en cada t (§5.1). El FOPDT se simula desde t = 0 con estados iniciales en régimen permanente (P9); en VB y VC esa condición inicial se calcula con las entradas del reposo (300 L/h y potencias nulas), que son las que tenía el banco, en lugar de las entradas de t = 0. Ningún parámetro cambia y la diferencia con la otra opción se extingue antes de los 900 s.

### 2.5 Réplicas: justificación (R3)

- n_rep = 3 en validación (fijado en H0).
- Ambos modelos predicen **la misma T4 medida** en cada réplica, así que la variación entre réplicas afecta a los dos RMSE de forma parecida: la diferencia RMSE_suave − RMSE_PRBS varía menos que cada RMSE por separado.
- Cota pesimista disponible: RMSE entre trayectorias de réplicas PI de octubre (lazo cerrado) 0.65–1.09 °C. En lazo abierto con entradas idénticas se espera menos.
- La incertidumbre de la media de la diferencia es σ_d/√n_rep; con n_rep = 3, σ_d/√3. El margen efectivo mínimo es 0.5 °C; se exige σ_d ≤ margen/2 (E2), lo que da una incertidumbre de la media ≤ 0.14 °C, menor que el efecto. **Esta justificación depende de σ_d, que no se conoce antes de medir.** Si E2 falla, el desenlace es "no concluyente", no NEG.
- **Piloto para revisar n_rep** `[AUTOR, 2026-11-03]`: la piloto no puede medir σ_d (aún no hay modelos), pero sí la repetibilidad de T4 con entradas idénticas (σ_T4, RMSE entre las dos repeticiones del tramo). Definición: σ_T4 = RMSE(T4_rep1 − T4_rep2)/√2 sobre el tramo, tras sus primeros 900 s (quedan 1600 s). Regla propuesta: si σ_T4 > 0.25 °C (la mitad del margen mínimo de 0.5 °C), n_rep sube a 5 por máscara `[AUTOR, 2026-11-04]`. La regla queda fijada en la versión congelada; la piloto se corre después de PS y solo la aplica, sin nueva congelación. El valor de σ_T4 y el n_rep resultante se registran antes de la primera corrida de identificación `[AUTOR, 2026-11-04: opción a]`. La piloto no entra al E-set. **Resultado (2026-11-30):** σ_T4 = 0.121 °C sobre 1328 s de los 1600 s (la réplica 1 se detuvo en t_corrida = 2228 s por una falla de adquisición; desviación aceptada por el autor), **n_rep = 3**. Detalle en `datos_campana/bitacora_campana.md`.

---

## 3. Exclusiones objetivas

| Regla de descarte | Detalle |
| --- | --- |
| Transitorio inicial | Primeros 900 s de cada corrida |
| Fallo de sensor | Muestra con T fuera de 0–100 °C, caudal fuera de 0–500 L/h, corriente fuera de 0–20 A, o valor faltante |
| Saturación | Muestras con comando > 400 L/h o caudal medido > 420 L/h |
| **Umbral a INV** | Si se descarta más del **5 %** de las muestras de una corrida (sin contar el transitorio), la corrida completa es INV `[AUTOR, 2026-11-04]` |

No se excluye ninguna réplica de validación por su resultado (P4).

---

## 4. Compuertas de validez (disparan INV en P6) `[AUTOR, 2026-11-04]`

| Compuerta | Criterio propuesto |
| --- | --- |
| V1 Integridad física | Pérdida de muestras > 2 %; cualquier PT100 saturado o fuera de rango; comando fuera del archivo programado en más de 1 muestra seguida; T1–T4 ≥ 48 °C, que además corta la corrida en forma automática porque en lazo abierto nada reduce la temperatura |
| V2 Estabilidad | Antes de iniciar: pendiente de T4 (mínimos cuadrados, 300 s previos) con valor absoluto ≥ 0.05 °C/min |
| V3 Paridad en línea | Ver §6 (diferencias de T ambiente y T0 entre IS e IP fuera de tolerancia). Corridas de validación: T ambiente media dentro de ± **5 °C** de la media de IS e IP; si no, INV y se repite |
| V4 Exclusión excesiva | Descarte > 5 % (§3) |
| **V5 Calidad de la referencia** (criterio ii de P0, E4) | En la validación, el modelo bilineal-PRBS a 1000 s **no supera a la persistencia**, **o** su FIT_H = 1 − RMSE_H / std(T4) es **< 50 %** (equivale a r²_H < 0.75 y a RMSE_H > 0.5·std(T4)) → la identificación es INV y se repite `[AUTOR, 2026-11-04]`. El IAE se informa, pero no sirve como compuerta: depende de la escala y de la duración. Cálculo, agregación por máscara y consecuencias en §4.1 `[AUTOR, 2026-12-09: v1.11]` |

### 4.1 Cálculo de V5 `[AUTOR, 2026-12-09: v1.11]`

V5 responde si el modelo de referencia de C0 (bilineal-PRBS, estimado con IP y congelado el 2026-12-03) predice bien en condiciones que no vio. Se evalúa sobre las corridas de validación, que no intervienen en el ajuste, con H = 1000 s, en los mismos instantes t que la métrica de §5.1 (desde los 900 s hasta el final de la corrida menos H, con las exclusiones de §3) y con la misma predicción del bilineal de §5.1.

1. **Por máscara.** V5 se evalúa por separado en B y en C, cada una con sus n_rep = 3 réplicas.
   - **Persistencia.** Predicción sin modelo: T̂4(t + H) = T4(t). Su RMSE_H se calcula en cada réplica con los mismos t que el del bilineal-PRBS.
   - **Primera exigencia.** Con R_p = media sobre las réplicas de la máscara del RMSE_H del bilineal-PRBS, y R_pers = media del RMSE_H de la persistencia, el modelo supera a la persistencia si **R_p < R_pers**. Si R_p ≥ R_pers, V5 falla en esa máscara.
2. **FIT_H por réplica, luego promedio.** En cada réplica j, FIT_H,j = 1 − RMSE_H,j / s_j, donde s_j es la desviación estándar muestral (divisor n − 1) de la T4 medida en los instantes t + H usados para RMSE_H,j. El FIT_H de la máscara es la media de los FIT_H,j de sus réplicas. **Segunda exigencia:** FIT_H de la máscara ≥ 50 %; si es menor, V5 falla en esa máscara.
3. **Consecuencia.** Si V5 falla en al menos una máscara, la identificación completa es INV, porque el modelo de referencia es uno solo para B y C: no se evalúan C0 ni C1 en ninguna máscara con esa identificación (§5.3, orden 0).
   - Se repiten IS e IP según §2.4 (el mismo día, una a continuación de la otra, en orden sorteado y registrado), tras una K que cumpla, con la paridad de §6 (V3), y se reestiman los tres modelos con el código congelado (`campana/estimar_modelos.py`) y los mismos b_i de NL (§5.6).
   - Las repeticiones se hacen con el cableado de la v1.10 (§1.1) y el reposo apagado (§2.4, v1.9): quedan en las condiciones eléctricas de la validación, a diferencia de IS e IP r1 (v1.7). Se declara y se informa.
   - VB y VC no se repiten: no son INV y no intervienen en el ajuste (R11 de P6). Se reevalúan con los modelos nuevos, con V3 recalculada frente a la media de T ambiente de la nueva IS e IP; una corrida de validación que no la cumpla es INV y se repite según V3.
   - La INV por V5 consume el intento de N de IS y de IP (§7). Si una repetición es INV por una causa que no sea un corte externo (§7.1), o si V5 vuelve a fallar con la nueva identificación, NOB a P4.
   - Las corridas nuevas se adquieren con `VERSION_P5 = "v1.11"` en el script de campaña (R10).

V5 se informa por máscara (R_p, R_pers y FIT_H con sus valores por réplica), cumpla o no. Un FIT_H alto sobre la validación no indica sobreajuste, porque esos datos no se usaron para estimar el modelo; el contraste entre el RMSE de identificación y el de validación se informa como diagnóstico, sin compuerta.

---

## 5. Plan de análisis y regla de desenlace

### 5.0 Construcción de los modelos

**Cuándo.** Tras adquirir IS e IP se estiman los tres modelos (bilineal-suave, bilineal-PRBS, FOPDT-PRBS) y se **congelan** (parámetros, código y hash) **antes de abrir los datos de validación**. Se registra la fecha de congelación. Ningún modelo se reajusta después de ver la validación.

**Estructura bilineal** (balance por etapa de P0), en **variables absolutas** (temperaturas en °C y caudal real, sin punto de operación) `[AUTOR, 2026-11-04]`: para i = 1…4,
C_i·dT_i/dt = ṁ·cp·(T_{i−1} − T_i) + g_i·Q_i − h_i·(T_i − T_amb),
con ṁ el caudal medido, cp del agua conocido, Q_i(t) = estado_i(t)·R_i·I_i(t)² medida (E8, §1.1), T_0 medida y **T_amb(t) medida** (sensor de T ambiente) `[AUTOR, 2026-12-03]`.
Parámetros por etapa: **C_i** (capacidad térmica, que pondera el término ṁ·cp), **g_i** (ganancia de potencia) y **h_i** (pérdidas). **Retardo de transporte: sin retardo entre etapas, con un retardo global** `[AUTOR, 2026-11-04]`. Es un retardo constante d, el mismo para todas las entradas (caudal medido, T0, T_amb y potencias): las ecuaciones se alimentan con u(t − d). En un sistema invariante en el tiempo equivale a retrasar la salida, y en MPC discreto suma d/Ts estados de retardo. d se estima en cada rama por búsqueda en grilla 0–200 s cada Ts, con el mismo procedimiento en ambas (PA3); los demás parámetros se estiman para cada d de la grilla y se queda el de menor costo. En la métrica (§5.1) se usan las entradas medidas desde t − d.

**Ecuación de medición** `[AUTOR, 2026-12-03]`: T_i,medida = T_i + b_i, con b_i el **desfase de cada sensor relativo al sensor de entrada** (T inlet). Los b_i no se estiman en la identificación: se fijan antes con las ventanas sin potencia de NL (§5.6) y se restan de T1–T4 medidas en el preprocesamiento de IS, IP y la validación, con los mismos valores en todas las corridas.

**Por qué T_amb medida y no un parámetro (cambio de la v1.8).** Hasta la v1.7, T_amb era una constante estimada. (i) **Transferencia:** en una planta real T ambiente cambia a lo largo del día y se mide; una metodología que la estima como parámetro libre no sirve allí. (ii) **Evidencia:** en la prueba del código de estimación (IS e IP, 2026-12-03) la T_amb estimada se fue a la cota de 0 °C en ambas ramas, con T ambiente medida de 23–24 °C: el término de pérdidas compensaba, probablemente, el desfase de los sensores (§5.6), no pérdidas al ambiente. Con T_amb como condición de borde medida, h_i conserva su sentido físico. El banco puede mostrar que esta estructura es la correcta, pero **no puede validar la respuesta del modelo cuando T_amb varía**: dentro de una corrida de 6000 s se mueve ≈ 0.5 °C (limitación declarada, §5.6).

**Riesgo conocido, declarado antes de estimar** `[AUTOR, 2026-12-03]`. En la misma prueba, con T_amb medida y los b_i fijos, h_i quedó en la cota de 0 en las cuatro etapas y en ambas ramas, y el déficit de energía (§5.6) lo absorbió g_i (≈ 0.55–1.03). En IS e IP, g_i·Q_i y h_i·(T_i − T_amb) crecen juntos al calentar (correlación 0.7–0.8) y no se separan. No se fija ningún parámetro adicional: C0 y C1 son claims de predicción y C3 compara los C_i, que sí quedan identificados. Si la estimación completa repite el resultado, se informa que **las pérdidas al ambiente no son identificables en IS e IP** y que el déficit del balance queda en g_i.

**Estimación.** Minimización del error de simulación libre de T1–T4 sobre todo el registro útil (tras 900 s), con parámetros positivos y acotados, integración con paso Ts, 10 puntos de partida aleatorios con semilla fija; se queda el de menor costo. Idéntico en ambas ramas (PA3).

**Incertidumbre de parámetros (C3).** **Bootstrap por bloques** `[AUTOR, 2026-11-04]`: el registro útil se parte en bloques de 1000 s; cada bloque se simula desde las temperaturas medidas en su inicio; se remuestrean bloques con reposición (200 remuestreos) y se reestima partiendo del óptimo. Intervalo al 95 % por percentiles. C3 compara los **C_i** entre ramas.

**FOPDT (C1).** T4 = suma de 5 canales de primer orden con retardo (caudal medido y 4 potencias), en **variables de desviación** respecto de un punto de operación calculado **solo con los datos de IP** (medias tras los primeros 900 s) y mantenido igual en la validación `[AUTOR, 2026-11-04]`; ganancias y constantes estimadas con el mismo criterio de error de simulación; retardos por búsqueda en grilla 0–200 s cada Ts. **T0 y T_amb no son entradas del FOPDT** `[AUTOR, 2026-12-03]`: en variables de desviación, un desfase constante de los sensores se cancela, y fijar la ganancia de T_amb con h y C del bilineal haría depender al FOPDT del modelo con el que se compara en C1. En una planta real ambas se agregarían como perturbaciones medidas (declarado como trabajo futuro). Ningún parámetro del FOPDT se toma del bilineal.

**Implementación** `[AUTOR, 2026-12-03]`. Los detalles que este texto no fija están en el encabezado de `campana/estimar_modelos.py` (P1–P13), aprobados por el autor: grilla uniforme de Ts = 2.2 s (temperaturas interpoladas; caudal y potencia con retención de orden cero), Euler implícito, simulación desde las T corregidas en t = 900 s, costo con T1–T4 a igual peso, ρ = 0.997 kg/L y cp = 4181 J/(kg·K), cotas (C_i 1–200 kJ/K, g_i 0.1–1.5, h_i 0–500 W/K; FOPDT: K_caudal ± 0.2 °C/(L/h), K_Q 0–20 °C/kW, τ 10–3000 s), semillas 20261111 (inicios) y 20261112 (bootstrap), bootstrap con d fijo en el óptimo y 5 bloques (el último de 1100 s), retardos del FOPDT por búsqueda coordenada (la grilla completa de 91⁵ combinaciones no es abordable), exclusiones de §3 en el punto de grilla más cercano, correlaciones de los parámetros (jacobiano y bootstrap) y los b_i de §5.6. El hash del script se registra al congelar los modelos.


### 5.1 Métrica (E1, E3, E7)

- Para cada instante t de la ventana de evaluación (tras el transitorio y hasta el final de la corrida menos H): se predice T4(t + 1000 s) con las entradas medidas (caudal medido y potencia medida Q_i de E8, §1.1) y se compara con la medición.
- **Bilineal:** se inicializa con las temperaturas medidas en t, corregidas por b_i (§5.0), y se simula 1000 s con las entradas medidas, T_amb incluida. El error se calcula contra T4 corregida: como b_4 es el mismo en la predicción y en la medición, el RMSE_H no cambia por la corrección.
- **Ambos modelos** se evalúan contra la misma T4 medida; el FOPDT no usa b_i (en desviación se cancela).
- **FOPDT:** sus estados internos no se miden; se simula de forma continua en toda la corrida, con salida y, y se ancla al valor medido: T̂4(t + H) = T4(t) + [y(t + H) − y(t)] `[AUTOR, 2026-11-04]`. Ambos modelos parten así del T4 medido en t (PA2 de C1).
- RMSE_H = raíz del promedio de los errores al cuadrado sobre todos los t de la ventana, por réplica.
- Agregación: media de RMSE_H sobre las n_rep réplicas de cada máscara, por modelo.
- E7: el mismo cálculo, separando los t según el caudal medido promedio en [t, t + H] en los tramos 200–267, 267–333 y 333–400 L/h.

### 5.2 Incertidumbre

Por máscara, con d_j = RMSE_H,j(suave) − RMSE_H,j(PRBS) en la réplica j, d̄ su media y σ_d su desviación estándar muestral:

- **Tipo A (entre réplicas):** u_A = σ_d/√n_rep.
- **Tipo B (PT100):** u_T = 0.15/√3 = 0.087 °C (distribución rectangular). Un sesgo común b de T4 cambia cada RMSE según ∂RMSE/∂b = ē/RMSE, con ē el error medio; como ambos modelos usan la misma medición, u_B = |ē_s/R_s − ē_p/R_p|·u_T, con cota u_B ≤ 2·u_T = 0.17 °C. El ruido aleatorio del sensor ya está en σ_d.
- **Combinada (ley de propagación de la GUM, primer orden):** u_comb = √(u_A² + u_B²).

**Justificación de réplicas (R3).** Con σ_d en su tope admitido (0.25 °C) y u_B en su cota, u_comb(3) = 0.23 °C y u_comb(5) = 0.21 °C, ambos menores que el efecto mínimo de 0.5 °C. σ_d real solo se conoce al medir; E2 lo controla.

### 5.3 Regla de desenlace de C0 (exhaustiva) `[AUTOR, 2026-11-04]`

Por máscara: R_p = RMSE_H(PRBS) medio, R_s = RMSE_H(suave) medio, M = máx(1.5·R_p, R_p + 0.5 °C), m = M − R_p, d̄ = R_s − R_p, y σ_d y u_comb de §5.2.

| Orden | Condición, por máscara | Desenlace de la máscara |
| --- | --- | --- |
| 0 | Falla V5 (referencia mala) | INV de la identificación (no es desenlace de C0). Basta que falle en una máscara para que la identificación sea INV y no se evalúe C0 ni C1 en ninguna (§4.1, punto 3) `[AUTOR, 2026-12-09: v1.11]` |
| 1 | σ_d > m/2 | No concluyente |
| 2 | σ_d ≤ m/2 y d̄ + u_comb ≤ m | Sostenido |
| 3 | σ_d ≤ m/2 y d̄ − u_comb > m | Refutado (NEG) |
| 4 | σ_d ≤ m/2, d̄ + u_comb > m y d̄ − u_comb ≤ m | No concluyente (banda intermedia) |

| Máscara B | Máscara C | Desenlace de C0 |
| --- | --- | --- |
| Sostenido | Sostenido | **Sostenido** |
| NEG | NEG | **NEG** |
| Sostenido | NEG o no concluyente (o al revés) | **PAR**, acotado a la máscara que se sostiene |
| NEG | No concluyente (o al revés) | **No concluyente** |
| No concluyente | No concluyente | **No concluyente** |

### 5.4 Reglas de los demás claims

| Claim | Sostenido | No sostenido |
| --- | --- | --- |
| C1 (B) `[AUTOR, 2026-11-04]` | Por máscara, con d₁ = RMSE_H(bilineal) − RMSE_H(FOPDT) y u_comb como en §5.2: d₁ + u_comb < 0 | NEG si d₁ − u_comb ≥ 0; no concluyente en la banda intermedia. Combinación de máscaras: la misma tabla de C0 |
| C2 (A) | Tasa máx. del comando ≤ 2 L/h·s, saltos ≥ 100 L/h, máximo ≤ 400 L/h | Cualquier violación (se verifica antes de correr: es el archivo de comando) |
| C3 (C, exploratorio) | Intervalos al 95 % de los parámetros del término ṁ·cp (los C_i, §5.0) de ambas ramas se solapan | No se solapan |
| C4 (C, exploratorio) | RMSE_H de la rama suave en 200–267 L/h mayor que en 333–400 L/h | Igual o menor |
| C7 (A) `[AUTOR, 2026-11-04]` | K(200)/K(400) ≥ 1.5 y K decreciente en 200 → 300 → 400 L/h. Con el intervalo de §5.5: límite inferior R − U > 1.5 y K(200) > K(300) > K(400) `[AUTOR, 2026-11-30]` | Cociente < 1.5 o K no decreciente; si el intervalo del cociente contiene 1.5, no concluyente. Con §5.5: R + U < 1.5, o K no decreciente; no concluyente si 1.5 está en [R − U, R + U] y K es decreciente `[AUTOR, 2026-11-30]` |

### 5.5 Análisis de la corrida NL (C7, E10) `[AUTOR, 2026-11-30]`

Se fija antes de adquirir NL, porque C7 es confirmatorio con datos no vistos.

**Ventanas.** Cada bloque de caudal b (200, 400 y 300 L/h, en ese orden) dura 3600 s y, desde la v1.7, es una corrida propia (NL200, NL400, NL300; §2.1): meseta apagada (0–1200 s del bloque), encendida (1200–2400 s) y apagada (2400–3600 s). En cada meseta se usan sus **últimos 300 s**: [900, 1200), [2100, 2400) y [3300, 3600) s desde el inicio del bloque. La primera ventana de cada bloque empieza justo al terminar el transitorio de 900 s (§3). Dentro de cada ventana se aplican las exclusiones de §3; si una ventana pierde más del 5 % de sus muestras, la corrida de ese bloque es INV (V4).

**Estimación por bloque.** Con T̄ el promedio de T4 y Q̄ el promedio de la potencia total medida Σ Q_i (E8, §1.1) en cada ventana:

- ΔQ_b = Q̄_enc − (Q̄_apag1 + Q̄_apag2)/2
- K_enc,b = (T̄_enc − T̄_apag1)/ΔQ_b (escalón 0 → 100 %) y K_apag,b = (T̄_enc − T̄_apag2)/ΔQ_b (escalón 100 → 0 %)
- **K_b = (K_enc,b + K_apag,b)/2** = [T̄_enc − (T̄_apag1 + T̄_apag2)/2]/ΔQ_b, en °C/kW. Una deriva lineal de T inlet o de T ambiente dentro del bloque se cancela en este promedio.

**Incertidumbre de K_b** (GUM, primer orden):

- **u_esc,b = |K_enc,b − K_apag,b|/2.** Recoge la asimetría entre ambos escalones (régimen no alcanzado del todo, deriva no lineal). Con solo dos estimaciones no hay grados de libertad para tratarla como tipo A estadístico: se usa como cota tipo B, sin reducirla.
- **u_ruido,b:** propagación de la incertidumbre de los tres promedios de T4 y de Q. La de cada promedio es s/√n_ef, con s la desviación estándar dentro de la ventana y n_ef = n·(1 − ρ₁)/(1 + ρ₁), con ρ₁ la autocorrelación de orden 1 de la serie en la ventana.
- **Componentes que se cancelan y no se suman:**
  - un sesgo constante del PT100 de T4, porque solo entran diferencias del mismo sensor;
  - los errores de escala de la potencia (calibración de los transmisores, R en frío, límite L5), porque afectan a K(200), K(300) y K(400) en el mismo factor y se cancelan en el cociente.
- u(K_b) = √(u_esc,b² + u_ruido,b²).

**Cociente e intervalo.** R = K(200)/K(400); u(R)/R = √[(u(K₂₀₀)/K₂₀₀)² + (u(K₄₀₀)/K₄₀₀)²]; incertidumbre expandida **U = 2·u(R)** (k = 2, ≈ 95 %). El intervalo del cociente es [R − U, R + U].

**"K decreciente":** K(200) > K(300) > K(400) con los valores K_b. Se informan también u(K_b) y cuántas de las dos comparaciones quedan dentro de ±2·u de la diferencia, pero no cambian el desenlace.

**Se informa:** las 6 estimaciones K_enc,b y K_apag,b, los 3 K_b con u(K_b), R con U, la fecha y hora de inicio y la T inlet inicial de cada bloque, las tres diferencias de T inlet media entre ventanas, la temperatura máxima de T1–T4 y, en cada ventana apagada, el desfase T4 − T inlet a potencia cero (informativo; no entra en C7).

**Justificación del umbral de 1.5** `[AUTOR, 2026-11-30]`. En régimen permanente, el balance por etapa es Q = ṁ·cp·(T_i − T_{i−1}) + pérdidas. Sin pérdidas, ΔT4 = Q/(ṁ·cp): K ∝ 1/ṁ y K(200)/K(400) = 2, la predicción del término bilineal. Un sistema lineal (FOPDT) tiene ganancia independiente del caudal: cociente 1. El umbral de 1.5 es el punto medio entre ambas hipótesis y se fijó antes de medir (2026-11-04).

- **Robustez frente a pérdidas.** Con pérdidas al ambiente h·(T − T_amb), K = 1/(ṁ·cp + h) y el cociente es (2a + h)/(a + h), con a = ṁ·cp a 200 L/h ≈ 232 W/K. Baja de 1.5 solo si h > a, es decir, si a 200 L/h se perdiera al ambiente cerca de la mitad de la potencia. Para cuatro colectores planos de ≈ 2 m² con U ≈ 4–8 W/m²·K se espera h ≈ 30–65 W/K, que da un cociente de ≈ 1.8–1.9.
- **Dirección de los sesgos conocidos.** A 200 L/h la dinámica es más lenta. Si la meseta no alcanza del todo el régimen, K(200) se subestima y el cociente baja. El umbral queda del lado conservador: puede dar un falso "no sostenido", no un falso "sostenido".
- **Riesgo conocido, declarado antes de medir.** En los últimos 300 s del reposo de las corridas piloto (≈ 300 L/h, régimen estable), el aumento T4 − T inlet es el **≈ 80 %** de Q/(ṁ·cp): P réplica 1 79 %, P réplica 2 80 %, PS réplica 1 80 % (`datos_campana/crudos/`). Si ese 20 % fueran pérdidas al ambiente, haría falta h ≈ 420–550 W/K y el cociente caería a ≈ 1.3. Esa explicación es poco plausible: la temperatura media del agua estaba solo 1.2–2 °C sobre la ambiente, y perder ≈ 800 W con esa diferencia exige un h unas 10 veces mayor que el esperable para los colectores. Las explicaciones alternativas no afectan a C7: un error de escala (caudalímetro, potencia o calor retenido en la carcasa de las resistencias, proporcional a Q) es igual en los tres caudales y se cancela en el cociente; un desfase entre los sensores de T inlet y T4 se cancela porque NL usa solo diferencias de T4 entre mesetas. La causa no está demostrada. El desfase a potencia cero que se informa en NL ayuda a distinguirla, sin modificar el análisis de C7.

**Verificación previa.** Con las 4 resistencias encendidas, la calibración del 27-11 da Σ R_i·I_i² ≈ 4.9 kW (± 8 % con la variación de tensión de red: 4.5–5.3 kW). A 200 L/h (ṁ·cp ≈ 232 W/K), el balance sin pérdidas da un aumento de 19–23 °C sobre T inlet. Con T inlet ≈ 20 °C, T4 quedaría en ≈ 39–43 °C, bajo el corte de 48 °C (V1). **Regla** `[AUTOR, 2026-11-30]`: si T inlet al inicio de NL supera 23 °C (margen < 2 °C con la potencia más alta), NL se pospone. Desde la v1.7 se aplica al inicio de cada bloque; solo es crítica en NL200, donde el aumento es mayor.

### 5.6 Desfases de los sensores de temperatura y balance de energía `[AUTOR, 2026-12-03]`

**Hallazgo.** En las 6 ventanas sin potencia de NL (§5.5: [900, 1200) y [3300, 3600) s de NL200, NL400 y NL300, 2026-12-02), las etapas marcan **menos** que la entrada aunque el ambiente esté 1.2–3.0 °C más caliente que el agua:

| Ventana | T amb − T in (°C) | T1 − T in | T2 − T in | T3 − T in | T4 − T in |
| --- | --- | --- | --- | --- | --- |
| NL200, 900 s | +1.55 | +0.20 | −0.52 | −0.82 | −0.41 |
| NL200, 3300 s | +1.20 | +0.04 | −1.12 | −1.40 | −0.88 |
| NL400, 900 s | +1.79 | −0.34 | −1.50 | −1.75 | −1.25 |
| NL400, 3300 s | +2.69 | −0.04 | −1.47 | −1.67 | −1.14 |
| NL300, 900 s | +2.78 | −0.18 | −1.48 | −1.68 | −1.19 |
| NL300, 3300 s | +2.98 | −0.10 | −1.52 | −1.73 | −1.19 |
| **b_i (media de las 6)** | | **−0.07** | **−1.27** | **−1.51** | **−1.01** |
| DE entre ventanas | | 0.19 | 0.40 | 0.36 | 0.32 |

**Por qué es un desfase de medición.** (i) Con potencia cero, ninguna pérdida al ambiente puede enfriar el agua 1.5 °C bajo la entrada con el ambiente más caliente. (ii) A 300 y 400 L/h el desfase es el mismo en los dos caudales y en las dos ventanas de cada bloque (900 y 3300 s; T2: −1.47 a −1.52 °C). Un retardo de transporte con T inlet derivando escalaría con 1/caudal, y un transitorio cambiaría con el tiempo; ninguno de los dos ocurre. (iii) Es ≈ 10 veces la tolerancia de ± 0.15 °C de un PT100 clase A; la causa probable está en la cadena de medición (tarjeta RTD), no demostrada.

**Cómo se fija b_i** `[AUTOR, 2026-12-03: opción i-a]`. Media de las 6 ventanas, sin seleccionar ninguna, con la desviación estándar entre ventanas como incertidumbre declarada (tabla). Los valores se calculan en `campana/estimar_modelos.py` desde los CSV de NL (hash registrado). Se descartaron: (a) estimar b_i en la identificación: en la prueba del código los b_i estimados salieron ≈ 1.2 °C más negativos que los de NL en las cuatro etapas y en ambas ramas, fuera de sus intervalos, y en la etapa 1 confundidos con g_1 y h_1 (|r| ≈ 0.95), es decir, absorbiendo algo distinto de un desfase; (b) corregir además la ganancia de calor desde el ambiente: con estas ventanas no es identificable (H ± 50–116 W/K); (c) usar solo las ventanas de 300–400 L/h o un b_i dependiente del caudal: sería una selección hecha después de ver los datos, y las dos ventanas de 200 L/h no coinciden entre sí. **No es posible una calibración externa:** los sensores no pueden retirarse a un baño común.

**Origen de los datos.** El diagnóstico y los b_i salen de las corridas NL (claim C7, ya analizadas; C7 usa solo diferencias de T4 y no se afecta) y de la prueba del código de estimación con IS e IP. **La validación (VB, VC) no se había corrido ni abierto.** Los b_i no se estiman con IS ni con IP.

**Limitaciones declaradas.**
- b_i es **relativo al sensor de entrada**: si T inlet tiene desfase, todos lo heredan. Para la dinámica no importa; para el término de pérdidas el efecto es menor (h pequeño).
- b_i es una constante válida cerca de 20 °C (todas las ventanas sin potencia están a la temperatura de entrada). No pudo verificarse si depende de la temperatura (sin calibración externa).
- b_i **depende del caudal**: a 200 L/h es 0.4–1.0 °C menor en magnitud que a 300–400 L/h, y además cambia dentro del bloque. Una explicación plausible, no demostrada, es la conducción por la vaina del sensor con menor transferencia al agua. Con b_i constante queda un error de ≈ ± 0.3–0.4 °C según el caudal, igual en ambas ramas (no afecta la comparación de C0) pero presente en las predicciones.
- La metodología contempla T_amb medida; **su efecto dinámico no pudo ser excitado en el banco** (≈ 0.5 °C de variación por corrida) y queda por validar en condiciones con variación ambiental significativa.

**Balance de energía (informativo, no cambia ningún claim).** Con K de NL (que usa diferencias de T4 y no depende de b_i), el aumento de T4 es el 86 %, 90 % y 91 % del balance sin pérdidas a 200, 300 y 400 L/h (Flow1). En la meseta encendida de NL, T4 − T inlet sin corregir da el 81 %, 82 % y 78 % (el ≈ 80 % que ya mostraban las pilotos); corregido por el desfase medido en el mismo bloque sube a 84 %, 91 % y 89 %, cerca de los valores de K: el desfase explica ≈ la mitad del déficit. El resto se ajusta con 1/K = (ε/γ)·ṁ·cp + h/γ (ε: escala del caudal; γ: escala de la potencia; ponderado por u(K)): con Flow1, ε/γ = 1.02 ± 0.03 y h/γ = 31 ± 9 W/K (χ² = 0.23, 1 g.l.); con Flow4, 0.96 ± 0.03 y 36 ± 9 W/K (χ² = 0.04). Los datos no distinguen el caudalímetro; ε y γ solo se separan como cociente, y pendiente e intercepto están correlacionados (−0.98). **Redacción para el artículo:** el residuo es compatible con pérdidas de h ≈ 30–36 W/K (± 9) y con escala unitaria del cociente caudal/potencia dentro de ± 3–4 %; no se afirma un reparto entre ambas.

---

## 6. Operacionalización de la paridad `[AUTOR, 2026-11-04]`

| PA | Implementación | Tolerancia |
| --- | --- | --- |
| PA1 C0 | Misma máscara A (mismo archivo) en IS e IP; mismo rango 200–400 L/h; IS e IP el mismo día | T ambiente media: |IS − IP| ≤ 3 °C; T0 al inicio: ≤ 1 °C |
| PA2 C0 | Mismo script de adquisición; caudal medido **sin filtrar** en ambas ramas (o el mismo filtro, declarado aquí); misma conversión de corriente a potencia (E8: calibración y R_i de §1.1); misma corrección de desfases b_i (§5.6) y T_amb medida en ambas ramas `[AUTOR, 2026-12-03]` | Identidad (mismo código y parámetros) |
| PA3 C0 | Mismo código de estimación (hash registrado), misma estructura, inicialización y criterio de parada; minimización del error de simulación | Identidad |
| PA5 C0 | Mismo script de métricas, mismas ventanas y descarte de 900 s | Identidad |
| PA6 C0 | IS e IP de igual duración | Número de muestras útiles: diferencia ≤ 1 % |
| PA2 C1 | FOPDT multientrada: caudal medido + 4 potencias, con retardo por canal | Identidad de entradas |
| PA3 C1 | Retardos buscados en una grilla declarada (p. ej., 0–200 s cada Ts), constantes y ganancias estimadas con el mismo criterio que el bilineal | Identidad de criterio |
| PA1, PA5, PA6 C1 | Mismos datos IP, mismas ventanas y réplicas | Identidad |

---

## 7. Presupuesto y reintentos

| Campo | Valor |
| --- | --- |
| Presupuesto modo A | K + P + PS + NL + IS + IP + V1–V6: 8 corridas de 6000 s + PS (≈ 2 h) + NL (3 corridas de 3600 s, ≈ 3.5 h con reposos) + caracterización y piloto + K diaria (≈ 30 min con reposo) → **≈ 5–6 jornadas** `[AUTOR, 2026-11-03: 2 máscaras]` |
| Restricción de H0 | Respetada: potencia solo binaria; comando ≤ 400 L/h |
| N máx. de reintentos | **1** por corrida planificada `[AUTOR, 2026-11-04]`. NL200, NL400 y NL300 son corridas planificadas distintas `[AUTOR, 2026-12-01]` |
| Interrupción por corte externo | No consume N, hasta **3 por corrida planificada** `[AUTOR, 2026-12-01]` (§7.1) |
| Al agotar N | NOB a P4. También al superar 3 interrupciones por corte externo en una corrida planificada (inviabilidad del laboratorio, con la causa registrada) |
| Límite de factibilidad (rescate) | v1, 2026-11-02: ≈ 4 ensayos de 6000 s + 10 h de análisis (no se usa en modo A salvo retorno desde P6) |

### 7.1 Interrupción por corte externo `[AUTOR, 2026-12-01]`

Una corrida del E-set se clasifica como **interrumpida por corte externo** si se cumplen las tres condiciones:

1. El banco pierde la alimentación: el LOGO deja de responder, el script se detiene (error Modbus en el lazo o vigilante de caudal) y, al revisar, el banco está sin energía o las protecciones del laboratorio están activadas.
2. El operador anota en la bitácora, en el momento, la causa ajena al banco: la carga externa conectada (por ejemplo, una herramienta en el mismo circuito) o el corte de la red observado en el laboratorio.
3. La causa no es el propio banco. Si las protecciones saltan sin una carga externa identificada, la corrida es INV común y consume N.

Una corrida interrumpida por corte externo es INV (se descarta completa del E-set, **sin calcular ninguna métrica ni estimación** con sus datos) y se informa en el artículo con su causa, pero **no consume N**. Como sus datos no se analizan, repetirla no permite elegir un resultado. Para que los reintentos sigan acotados (R4 de la metodología), se admiten hasta **3** interrupciones por corte externo por corrida planificada; la cuarta lleva a NOB por inviabilidad del laboratorio.

### 7.2 VB réplica 1, intento 1 (2026-12-06): INV común `[AUTOR, 2026-12-06]`

Lanzada a las 12:31 con la K réplica 8 vigente. Reposo de 539 s con las 4 resistencias encendidas (estado inicial de la máscara B, regla de la v1.8); tramo desde las 12:40:45. A las 12:50:31 (t = 580 s) el LOGO dejó de responder (error Modbus al leer la corriente) y el script apagó resistencias y bomba; saltó la protección del laboratorio. En ese instante había 2 resistencias encendidas (≈ 18 A), tras ≈ 15 min seguidos con las 4 (≈ 34 A, ≈ 5.1 kW) y ≈ 3.5 min con 3: disparo térmico por calor acumulado. **El operador confirmó que no había otra carga en el circuito**, así que no se cumple la condición 3 de §7.1: **INV común, consume N**. Con N = 1, VB réplica 1 queda sin reintentos adicionales: si el próximo intento es INV por una causa que no sea un corte externo (§7.1), la regla de §7 lleva a NOB a P4. Sus datos no se analizan (no se calcula ninguna métrica ni estimación). Detalle en `datos_campana/bitacora_campana.md`.

La v1.9 corrige la causa física de esta INV (reposo apagado, §2.4), como permite la sección P5 de la metodología tras una INV, sin modificar la matriz de corridas, N ni el plan de análisis. No es una desviación.

### 7.3 VB réplica 1, intento 2 (2026-12-06): INV; no consume N (desviación 5) `[AUTOR, 2026-12-06]`

Lanzada a las 13:05 con la v1.9 y la K réplica 8 vigente, 15 min después del disparo del intento 1. Reposo de 312 s con todo apagado; tramo desde las 13:11:10. A las 14:04:07 (t ≈ 3170 s) el LOGO dejó de responder (error Modbus en la lectura de las válvulas solenoides) y el script apagó resistencias y bomba: saltó otra vez el automático del circuito 1, con R1 y R4 encendidas (≈ 18 A), sin carga externa. Por §7.1 (condición 3) es INV común; como VB réplica 1 ya había consumido su reintento, la regla de §7 llevaba a NOB a P4.

**Diagnóstico (solo fases, estados de las resistencias, corrientes y hora del corte; sin métricas ni modelos).**
- La carga total del banco al disparar no superaba la que el laboratorio soportó en corridas completas: corriente eficaz total en los 20 y 30 min previos ≈ 21.9 A, frente a 21.1–21.6 A sostenidos 100 min en IP e IS y ≈ 33.6 A durante 1200 s en cada parte de NL.
- Los dos disparos (intentos 1 y 2) ocurrieron con R1 y R4 encendidas y ninguna otra. El autor confirmó que el automático que salta es de 16 A y alimenta R1, R4, el LOGO y la bomba (circuito 1).
- Tiempo con R1 y R4 encendidas a la vez, por máscara (total / tramo continuo más largo / máximo en 30 min): A 19 % / 337 s / 35 %; **B 45 % / 790 s / 62 %**; C 29 % / 456 s / 49 %. La máscara B carga el circuito 1 mucho más que la A, con la que IS e IP terminaron. El reposo apagado de la v1.9 corrigió solo una parte: la causa de fondo es que cada par de resistencias supera el nominal de su circuito.

**Decisión del autor:** el intento 2 **no consume N** (desviación 5, §8). Corrección física: una resistencia por circuito como máximo (§1.1), verificada con K tras el recableado (§2.1). Los datos del intento 2 no se analizan. Las interrupciones de VB réplica 1 quedan así: intento 1 INV común (consumió N); intento 2 INV sin consumir N. El próximo intento es el último: si es INV por una causa que no sea un corte externo (§7.1), NOB a P4.

---

## 8. Decisiones del autor para congelar P5

Congelaciones de la v1, la v1.1 y la v1.2 autorizadas y efectuadas por el autor el 2026-11-04. v1.3 congelada por el autor el 2026-11-25 (potencia medida, umbral de 5 %). v1.4 congelada por el autor el 2026-11-27 (K diaria contra los medidores, sin V6, calibración del 27-11). v1.5 congelada por el autor el 2026-11-27 (P desde la PS réplica 1; PS réplica 2 con consigna relativa). v1.6 congelada por el autor el 2026-11-30 (análisis de NL en §5.5: K con ambos escalones, intervalo del cociente, justificación del umbral de 1.5 y regla de T inlet ≤ 23 °C). v1.7 congelada por el autor el 2026-12-01 (ventana horaria de 07:30 a 18:00, NL en tres corridas, regla de interrupción por corte externo y desviaciones declaradas). v1.8 congelada por el autor el 2026-12-03 (T_amb medida como entrada del bilineal, desfases b_i fijos desde NL, riesgo de identificabilidad de h_i declarado y desviación 4). v1.9 congelada por el autor el 2026-12-06 (reposo con todas las resistencias apagadas tras la INV de VB réplica 1, intento 1; inicialización del FOPDT de la validación con las entradas del reposo). v1.10 congelada por el autor el 2026-12-06 (una resistencia por circuito, K tras cambios de cableado y desviación 5). v1.11 congelada por el autor el 2026-12-09 (precisiones de V5 en §4.1).

**Precisiones de V5 (v1.11)** `[AUTOR, 2026-12-09]`. El texto de V5 (§4) no fijaba tres puntos: (1) si se evalúa por máscara o con las 6 corridas juntas, (2) qué std(T4) entra en FIT_H y cómo se agregan las réplicas, y (3) qué pasa si falla en una sola máscara. El autor aprobó las tres precisiones de §4.1 el 2026-12-09, con la adquisición de la validación cerrada (6 de 6 corridas válidas) y **antes de calcular cualquier métrica sobre ella**: ni V5, ni RMSE_H, ni ningún otro valor de VB o VC se había calculado. Las precisiones siguen lo que ya implicaban §5.1 (media de RMSE_H sobre las réplicas) y §5.3 (orden 0 por máscara) y el texto de V5 («la identificación es INV y se repite»); no cambian ningún umbral. No es una desviación de la metodología: aclara el plan de análisis antes de aplicarlo.

**Desviaciones de la metodología declaradas en la v1.7** `[AUTOR, 2026-12-01]`. La sección P5 de la metodología (retorno INV) establece que una corrida INV consume un intento de N, y que tras una INV el rediseño se limita a corregir su causa física o de adquisición, sin modificar la matriz de corridas ni N. La campaña ya tenía una INV del E-set (K réplica 1, 27-11) y desde el 01-12 tiene la de NL intento 1. La v1.7 se aparta de esa regla en tres puntos, por decisión del autor, y los tres se informan en el artículo:

1. **NL intento 1 no consume N.** La decisión es posterior a la INV y se refiere a ella.
2. **Regla de interrupción por corte externo (§7.1).** Regla general hacia adelante: cambia la forma de contar N para una causa ajena al banco, con criterio objetivo y tope de 3.
3. **NL dividida en tres corridas (§2.1).** Cambia la matriz de corridas. El plan de análisis de §5.5 (ventanas, K_b, incertidumbre, cociente, regla de C7) no cambia.

**Desviación de la metodología declarada en la v1.8** `[AUTOR, 2026-12-03]`. **4. Cambio de la estructura del bilineal después de ver datos del E-set:** T_amb pasa de parámetro estimado a entrada medida, y se agrega la corrección fija de desfases b_i. El diagnóstico salió de las corridas NL (C7) y de la prueba del código de estimación con IS e IP; la estimación de los modelos no se había congelado y **la validación no se había corrido ni abierto**. El cambio se aplica igual a ambas ramas (PA2, PA3), así que no favorece a ninguna en C0. Las decisiones posteriores a la prueba que no cambian la estructura (no fijar h ni g; b_i con las 6 ventanas sin seleccionar) se registran en §5.0 y §5.6.

**Desviación de la metodología declarada en la v1.10** `[AUTOR, 2026-12-06]`. **5. VB réplica 1, intento 2, no consume N.** Por §7.1 (condición 3) era INV común, y con N agotado llevaba a NOB a P4. La decisión es posterior a la INV y se refiere a ella, como la desviación 1. Se apoya en datos objetivos registrados en §7.3: la carga total del banco al disparar era igual o menor que la que el laboratorio soportó en IP e IS, y la causa es la distribución de las resistencias en circuitos de 16 A, una limitación de la instalación del laboratorio y no del diseño de la corrida ni de sus datos. Va acompañada de una corrección física verificable (§1.1, K tras el recableado). Los datos del intento 2 no se analizan, así que repetir la corrida no permite elegir un resultado. Se informa en el artículo.

El cambio de horario (§2.4) no es una desviación: el horario no está entre los elementos que la metodología congela tras una INV, y corrige directamente la causa física (sobrecarga del circuito compartido en las horas de mayor uso del laboratorio).

**Revisión de las secuencias PI existentes (2026-11-04).** Cinco ensayos PI (oct–nov y marzo 2026), con consigna T4 = 35 °C en los de octubre, tras los primeros 900 s: duran ≈ 4200–4540 s (se exigen 6000 s); comando entre 100 y ≈ 280 L/h; entre 38 % y 94 % del tiempo bajo 200 L/h, fuera del rango de H0. Tampoco son binarias: el ciclo de trabajo toma valores intermedios. Con T0 ≈ 18.5 °C y un índice de calor ≈ 3750 L/h·°C, un caudal medio de 300 L/h corresponde a una consigna T4 ≈ 31 °C. **Corrección (2026-11-27):** ese índice venía de ensayos con las resistencias casi siempre encendidas; con la máscara PS el índice medido es ≈ 1650 L/h·°C, y la consigna de 31 °C resultó inalcanzable (§2.1, PS réplica 1).

## Historial

| Versión | Fecha | Cambio | Motivo |
| --- | --- | --- | --- |
| v0 | 2026-11-03 | Borrador completo | Inicio de P5 |
| v0.1 | 2026-11-03 | Explicación de máscaras; 2 máscaras de validación (PAR habilitado; retorno PRE a P0); construcción de los modelos (§5.0); piloto con repeticiones para revisar n_rep; V5 relativo; resolución efectiva en vez de bits | Respuestas del autor |
| v0.2 | 2026-11-04 | Misma máscara A en IS e IP; T ambiente registrada, no usada como entrada; V5 expresado como FIT_H; definición de σ_T4; propuesta sin retardo; corrida de no linealidad señalada como omisión de P2/P3 | Respuestas del autor |
| v0.3 | 2026-11-04 | V5 FIT_H ≥ 50 %; bootstrap por bloques; corrida NL y regla de C7; validación alternando máscaras; tolerancia de T ambiente en validación (V3) | Decisiones del autor |
| v0.4 | 2026-11-04 | Confirmados: sin retardo, umbral de la piloto, compuertas V1–V4 con ±5 °C, INV 5 %, N = 1, paridad; pinza ANENG ST181 y multímetro UNI-T UT89X | Decisiones del autor |
| v0.5 | 2026-11-04 | Retardo global constante (sin retardo entre etapas); C7 tipo A con umbral 1.5 confirmado. Sin pendientes | Decisiones del autor |
| v0.6 | 2026-11-04 | La piloto aplica la regla de n_rep fijada en la versión congelada (antes decía "antes de congelar") | Inconsistencia con §2.4; opción a del autor |
| v0.7 | 2026-11-04 | Bilineal en variables absolutas; FOPDT en desviación con punto de operación de IP; inicialización anclada del FOPDT en la métrica (sin ella, RMSE_H no estaba definido para C1). Sin pendientes | Decisiones del autor |
| v0.8 | 2026-11-04 | Fórmula u_comb (GUM) y justificación numérica de n_rep; entradas y máscara C actualizadas; congelación retenida por puntos abiertos en R1 y R12, listados en §8 | Revisión previa a congelar |
| v0.9 | 2026-11-04 | Regla de C0 con u_comb y tabla de combinación; C1 por máscara; máscara A ≥ 6 transiciones; máscara B con semilla; exactitud de pinza y multímetro; sin filtro RTD; las secuencias PI registradas no cumplen H0: propuesta de corrida PS | Decisiones del autor y revisión de datos |
| v0.10 | 2026-11-04 | Máscara PS generada por el script; exportación al formato de `fast_cloud_data`; la nube actual (≈ 1190 s, no binaria) no se reutiliza | Observación del autor |
| v0.11 | 2026-11-04 | Corrida PS aprobada; propuesta de horario de corridas y alternancia de máscaras por turno | Pregunta del autor y datos de T inlet y T ambiente |
| **v1** | 2026-11-04 | Horario 09:00 y 11:30; datos crudos en `datos_campana/crudos/`; agregación por n_rep; PRBS periódica hasta 6000 s. **P5 congelada** | Decisión del autor |
| **v1.1** | 2026-11-04 | Orden K → PS → P; tramo de P de 2500 s (1600 s útiles para σ_T4); criterio de reposo por regresión sobre 300 s; corte a 48 °C (V1); arranque de PS sin salto; escalón de t = 0 declarado; V e I de K anotadas a mano; C3 precisa que los parámetros son los C_i; K entra al E-set por E8. **P5 congelada**, antes de adquirir datos. Código de campaña: commit `75690ba` de `banco-control-identificacion` | Revisión del código de campaña; decisión del autor sobre P |
| **v1.2** | 2026-11-04 | ±0.1 A y ±0.1 V no eran exactitud: resolución 0.01 A y 0.1 V; exactitud nominal de fuentes secundarias, por confirmar en los manuales; rango anotado en K. **P5 congelada**, antes de adquirir datos | Corrección del autor |
| **v1.3** | 2026-11-25 | Potencia medida en cada muestra, Q_i = estado_i·R_i·I_i² (§1.1), con transmisores calibrados el 24-11 y R en frío; K pasa a verificar la calibración (690 s, sin la etapa al 50 %) con umbral de 5 %; nueva compuerta V6 (5 % en corriente); fallo de sensor incluye la corriente; pinza solo para comparaciones relativas. Retorno RTP a P2–P4 (L5, S1, E8). Medidores DIN de R2 y R3 intercambiados, sin efecto en E8. **P5 congelada**, antes de adquirir datos | Reguladores de fase, pinza no true RMS, perillas no aseguradas y caída de tensión de red; decisión del autor |
| **v1.4** | 2026-11-27 | K al inicio de cada día de campaña, con criterio transmisor frente a medidor DIN (≤ 5 %) y exenta de la regla de las 09:00; se elimina la compuerta V6; calibración vigente del 27-11. Cambios motivados por los datos de K (réplicas 1 y 2) y de la calibración del 27-11: la tensión de red varía ≈ 4 % en una hora y el criterio de la v1.3 (cuentas absolutas frente al 24-11) fallaba sin falla de los sensores. Ninguna corrida del E-set se había ejecutado ni evaluado. K réplica 1: fuente de los transmisores a 32 V y canal de R1 defectuoso (INV, causa física corregida); K réplica 2: criterio de la v1.3 no cumplido (−8 a −10 %, tensión de red baja), por lo que se recalibró según la v1.3. **P5 congelada** | Decisión del autor |
| **v1.5** | 2026-11-27 | P sale de la PS réplica 1 (t = 1000–3500 s; antes, "tramo de la validación"); PS réplica 2 con consigna T inlet + 5.5 °C para generar `comando_V`; corrección del índice de calor de §8. Corridas del E-set aún no ejecutadas. **P5 congelada** | PS réplica 1 no apta para validación: consigna de 31 °C inalcanzable con la máscara PS (error de diseño en §8); decisión del autor |
| **v1.6** | 2026-11-30 | Nueva §5.5: estimación de K por bloque con ambos escalones, incertidumbre (asimetría entre escalones y ruido con n efectivo), cociente con U (k = 2), verificación del margen a 48 °C y justificación del umbral de 1.5 con el riesgo del balance de ≈ 80 % observado en las piloto; regla de C7 expresada con ese intervalo; resultado de la piloto (σ_T4 = 0.121 °C, n_rep = 3) anotado en §2.5. Ninguna corrida del E-set ejecutada. **P5 congelada** | La regla de C7 citaba "el intervalo del cociente" sin definir su cálculo; decisión del autor |
| **v1.7** | 2026-12-01 | Ventana horaria de 07:30 a 18:00 a criterio del operador, en lugar de los turnos de 09:00 y 11:30; IS e IP seguidas; alternancia del orden de B y C; NL en tres corridas (NL200, NL400, NL300) el mismo día, sin cambios en §5.5; NL intento 1 INV por corte externo, sin consumir N; regla de interrupción por corte externo (§7.1, tope de 3); desviaciones de la metodología declaradas en §8. Datos del E-set adquiridos antes: K réplicas 3–5 y NL intento 1 (INV). **P5 congelada** | INV de NL del 01-12 por sobrecarga del circuito eléctrico compartido; decisiones del autor |
| **v1.8** | 2026-12-03 | T_amb pasa a entrada medida del bilineal (antes, constante estimada), con el retardo global d; ecuación de medición con desfases b_i relativos al sensor de entrada, fijados con las 6 ventanas sin potencia de NL y restados en el preprocesamiento (nueva §5.6, con su justificación, limitaciones y el balance de energía); FOPDT sin T0 ni T_amb (declarado); detalles de implementación P1–P13 aprobados; riesgo de h_i no identificable declarado; desviación 4 en §8. Modelos aún no estimados; validación no corrida | Prueba del código de estimación: T_amb estimada en la cota de 0 °C; desfases de los PT100 en NL; criterio de transferencia del autor |
| **v1.9** | 2026-12-06 | Reposo previo a cada corrida con todas las resistencias apagadas (antes, estado inicial de la máscara); escalón de potencia en t = 0 declarado; FOPDT de la validación con estados iniciales en régimen permanente con las entradas del reposo; efecto sobre IS e IP (reposo de la v1.8) declarado en §2.4; VB réplica 1, intento 1, INV común que consume N (§7.2). Datos del E-set adquiridos antes: K réplicas 7 y 8 y VB r1 intento 1 (INV, no analizada); validación no abierta. **P5 congelada** | INV de VB réplica 1, intento 1: disparo térmico de la protección del laboratorio con ≈ 15 min seguidos a las 4 resistencias (reposo de la máscara B), sin carga externa; decisión del autor |
| **v1.10** | 2026-12-06 | Una resistencia por circuito como máximo: R1 (con LOGO y bomba) y R2 en los circuitos de 16 A del banco, R3 y R4 en dos circuitos del laboratorio contiguo (§1.1); K obligatoria tras cualquier cambio en el cableado de potencia (§2.1); VB réplica 1, intento 2, INV que no consume N (§7.3, desviación 5 en §8). Datos del E-set adquiridos antes: VB r1 intento 2 (INV, no analizada); validación no abierta. **P5 congelada** | Segundo disparo del automático de 16 A del circuito 1 (R1 y R4 encendidas) con carga total igual o menor que la de IP e IS; diagnóstico por máscara; decisión del autor |
| **v1.11** | 2026-12-09 | Precisiones de V5 (nueva §4.1): evaluación por máscara con la media de RMSE_H sobre las réplicas frente a la persistencia (R_p < R_pers); FIT_H por réplica con s_j de la T4 medida en t + H, promediado por máscara (≥ 50 %); si falla en una máscara, INV de toda la identificación: se repiten IS e IP con el cableado de la v1.10, se reestiman los modelos con el código congelado y se reevalúan VB y VC sin repetirlas; nota en §5.3 (orden 0) y en §8. Sin cambios de umbrales, modelos, matriz ni datos. Datos del E-set adquiridos antes: K réplicas 9–11, VB r1–r3 y VC r1–r3 (validación completa, sin ninguna métrica calculada). **P5 congelada** | V5 no fijaba la agregación por máscara, el cálculo de FIT_H ni la consecuencia de una falla en una sola máscara; decisión del autor previa a abrir la validación |
