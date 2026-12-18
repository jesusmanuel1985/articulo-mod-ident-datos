# Bitácora de la campaña P5

Registro de intentos fallidos, intervenciones físicas y cambios de código de adquisición (log de robustez, R9 de P5). Las corridas K réplica 1 y 2, la calibración del 27-11 y la PS réplica 1 están descritas en el historial de `P5_Diseno.md` (v1.4 y v1.5).

## 2026-11-30

### P réplica 1, intento 1 (08:19, P5 v1.5, commit `70c506f`): fallido, causa de adquisición

- Archivos: `P5v1.5_P_r1_run_18_Test_taken_at_2026-11-30_08-19-50_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_P_r1_intento1.txt`.
- La lectura de caudal (canal Redis `flows_channel`, puerto 6390) dejó de actualizarse a las 08:22:54 (t = 184 s, durante el reposo): Flow1 fijo en 281.67 L/h y Flow4 en 305.15 L/h hasta el final. El autor confirmó que el Redis de caudal dejó de funcionar durante la prueba.
- Los servidores de válvula controlan con esa misma lectura. Desde el inicio de P (t = 680.6 s) el comando bajó a 200–266 L/h, bajo el valor congelado, y la válvula cerró hasta caudal real cero. El autor abrió la válvula manual de emergencia en t ≈ 1006 s; Tp3 y Tp4 subieron a 36.1 y 36.8 °C (t = 1018 s) por el agua detenida en los colectores con R3 encendida. Detenida por el autor en t = 1077 s (t_corrida ≈ 397 de 2500 s).
- Además, el canal de corriente de R4 (AI2) saltaba entre 0.02 y 20.0 (≈ 1 y 1000 cuentas) con R4 encendida; en la PS réplica 1 estaba estable.
- No se usa para σ_T4.

### Intervención en el canal de corriente de R4 (entre 08:40 y 09:13)

- El autor revisó y aseguró las uniones de los cables hacia el condensador del filtro RC de R4. No identificó un punto suelto en particular; la causa probable es un contacto deficiente.
- Pruebas con `prueba_resistencia_corriente.py` (commit `c46cb41`), en `pruebas_resistencia_2026-11-30/`:
  - 09:13 y 09:17: 18 y 23 cuentas con R4 encendida. No válidas: un `Server_PWM_heating_resistance.py` de la corrida anterior seguía abierto y escribía 0 en la bobina de R4.
  - 09:21, con el servidor PWM cerrado: 343.9 cuentas (DE 2.9; 337–350), 8.97 A con la calibración del 27-11. En la calibración del 27-11, R4 sola: 343.6 cuentas y 8.98 A en el medidor DIN. Ninguna lectura en 0 ni en fondo de escala. La calibración sigue vigente.

### P réplica 1, intento 2 (09:26, P5 v1.5, commit `a242fe8`): fallido, causa de adquisición

- Archivos: `P5v1.5_P_r1_run_18_Test_taken_at_2026-11-30_09-26-16_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_P_r1_intento2.txt`.
- El lazo principal se congeló en t = 1326.6 s (t_corrida ≈ 639 de 2500 s), con el gráfico sin responder. La última línea del terminal es `tiempo: 1326.6 s`, sin error. Causa probable: un paquete UDP perdido en la lectura de temperatura (Raspberry Pi 192.168.1.102:2227); el socket no tenía timeout y `recvfrom` quedó esperando sin límite.
- Al congelarse no corrió la rutina de apagado: R1 y R2 quedaron al 100 % con la válvula en 200 L/h hasta que el autor cerró las ventanas.
- Hasta el congelamiento, caudal y corriente de R4 normales. No se usa para σ_T4.

### Cambios de código de adquisición (rama `campana-identificacion-p5`)

- `2dbbd52`: vigilante de caudal. Si el último mensaje de `flows_channel` tiene más de 20 s, o no llega ninguno en 60 s desde el arranque, la corrida se detiene con la rutina de apagado.
- `c46cb41`: `prueba_resistencia_corriente.py`, prueba de un canal de corriente con una resistencia.
- `a0e9c14`: timeout de 1 s y 3 reintentos en la lectura UDP de temperatura, con descarte de respuestas atrasadas; cualquier error del lazo pasa por la rutina de apagado y queda en `output.txt`.
- Ninguno cambia el diseño de P5 (señales, matriz, compuertas, análisis).

### Observaciones pendientes

- `main_control_rec.py` abre los servidores con `cmd /c start powershell -NoExit`; los `.kill()` del final no los cierran y quedan corriendo entre corridas. Mientras no se corrija, el operador cierra todas las ventanas de servidores antes de cada corrida.
- Los servidores se lanzan desde `C:/Users/PC2/OneDrive/Documents/Códigos Sistema de Control/`. En el PC esa carpeta tiene en uso la rama `campana-identificacion-p5` (el autor ejecuta y sincroniza la campaña desde ahí), así que los servidores son los de la rama y el `commit` del meta los cubre. Corrige una observación anterior de esta bitácora, que suponía otra carpeta.

### Decisión del autor sobre reintentos `[AUTOR, 2026-11-30]`

Los intentos fallidos de la piloto P **no consumen N** (§7 de P5, N = 1 por corrida planificada). Motivos: P y PS son piloto y no entran al E-set (encabezado de P5); en la metodología los reintentos se cuentan por corridas INV, que son corridas del E-set que violan V1–V4; y ninguno de los dos intentos alcanzó a producir σ_T4, por lo que repetir no permite elegir un resultado. Es una interpretación del texto congelado: N y su alcance no cambian, y no se emite una nueva versión de P5. Los intentos quedan reportados en esta bitácora.

### P réplica 1, intento 3 (10:21, P5 v1.5, commit `a0e9c14`): incompleta, detenida por el vigilante

- Archivos: `P5v1.5_P_r1_run_18_Test_taken_at_2026-11-30_10-21-27_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_P_r1.txt`.
- Inicio del tramo en t = 628.7 s (reposo de 629 s). Los mensajes de caudal dejaron de llegar a las 11:08:44; a los 21 s el vigilante detuvo la corrida en t = 2858.7 s (t_corrida = 2227.8 de 2500 s) y ejecutó la rutina de apagado. Tercera caída del servidor de caudal en el día.
- Hasta el corte: comando idéntico a `comando_P.csv` salvo el escalón declarado en t = 0; máscara sin discrepancias (856 muestras fuera de ± 3 s de una transición); caudal medido − comando tras 900 s: +3.9 ± 15.7 L/h; T1–T4 máx. 34.3 °C; T inlet media 20.23 °C.

### P réplica 2 (11:16, P5 v1.5, commit `6ebd930`): completa

- Archivos: `P5v1.5_P_r2_run_18_Test_taken_at_2026-11-30_11-16-29_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_P_r2.txt`.
- Inicio del tramo en t = 625.1 s; termina con «Fin de la corrida P: 2500 s». Comando idéntico salvo el escalón de t = 0; máscara sin discrepancias (982 muestras); caudal medido − comando tras 900 s: +3.3 ± 17.3 L/h; T1–T4 máx. 34.1 °C; T inlet media 20.06 °C.

### σ_T4 y n_rep `[AUTOR, 2026-11-30: opción A]`

- Cálculo: T4 de cada réplica interpolada linealmente a una grilla común de 1 s en t_corrida; σ_T4 = RMSE(T4_r1 − T4_r2)/√2.
- Ventana disponible: 900–2228 s (**1328 s de los 1600 s** que define P5, §2.5), por el corte de la réplica 1.
- **σ_T4 = 0.121 °C** (RMSE de la diferencia 0.172 °C; diferencia media +0.023 °C; máx. |diferencia| 0.57 °C). Con grilla de 2.2 s: igual a tres decimales.
- Cota: para que σ_T4 sobre los 1600 s superara 0.25 °C, los 272 s faltantes tendrían que tener una diferencia RMS de 0.77 °C, mayor que la máxima diferencia puntual observada en la ventana.
- **Desviación aceptada por el autor:** σ_T4 sobre 1328 s en lugar de 1600 s. **n_rep = 3** por máscara, registrado antes de la primera corrida de identificación.

### PS réplica 2 (12:59, P5 v1.5, commit `9eba2d8`): completa, apta para validación

- Archivos: `P5v1.5_PS_r2_run_18_Test_taken_at_2026-11-30_12-59-44_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_PS_r2.txt` y logs de los servidores en `logs_servidores_PS_r2/`. Primera corrida con los servidores sin ventana.
- Inicio del tramo en t = 570.3 s. Consigna 25.52 °C (T inlet 20.02 °C + 5.5 °C). Termina con «Fin de la corrida PS: 7000 s». Muestreo de 2.21 s (mediana), sin huecos > 5 s; máscara sin discrepancias (3026 muestras fuera de ± 3 s de una transición); 1.90 resistencias encendidas en promedio.
- Comando del PI en t = 1000–7000 s: 200–400 L/h, media 324 L/h; 3.0 % del tiempo en 200 L/h y 3.8 % en 400 L/h; variación máxima entre muestras 1.8 L/h·s. Por octavos del rango (200–400 L/h): 6, 3, 10, 13, 11, 19, 22 y 16 %. Caudal medido − comando tras 900 s: −1.7 ± 23.5 L/h.
- T4: media 25.29 °C, error RMS respecto de la consigna 3.39 °C; T1–T4 máx. 32.7 °C. T inlet 19.4–20.3 °C, T amb media 23.9 °C. El seguimiento de la consigna no se evalúa: la validación solo usa el comando.
- **Apta para validación** (a diferencia de la réplica 1): el comando recorre todo el rango de H0 y casi no satura. `comando_V.csv` generado con `campana/generar_senales.py` (sp F1 retenido entre muestras y llevado a 1 s; 6001 valores, media 324.1 L/h), con el hash del CSV de origen en `manifiesto.json`. Los demás archivos de señales no cambiaron (hashes iguales). Copiado a `senales_p5/` de la rama de campaña. El primer valor (361.8 L/h) produce un escalón desde los 300 L/h del reposo en t = 0, como en P.
- `server_reg_valve_1.log` tiene un `TypeError` (`len() of unsized object`). Ocurre en la rutina de apagado: `main_control_rec.py` publica un 0 escalar en el canal de la válvula y el servidor espera una lista. El servidor termina un instante antes de que `detener_servidores()` lo cierre. Es el mismo comportamiento de antes, que no se veía porque quedaba en una ventana. No afecta los datos. Los otros dos logs están vacíos: el servidor de caudal no tuvo caídas.

### Cambio de etiqueta de versión

- `campana_p5.py`: `VERSION_P5 = "v1.6"`. Desde NL, los nombres de archivo y el meta llevan la versión congelada vigente. La v1.6 solo cambia el análisis de NL (§5.5); las señales y el código de adquisición no cambian.

## 2026-12-01

### K réplica 3 (07:50, P5 v1.6, commit `94b9deb`): no cumple, causa física en el canal de R4

- Archivos: `P5v1.6_K_r3_run_18_Test_taken_at_2026-12-01_07-50-59_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_K_r3.txt`, lecturas de los medidores DIN en `prueba K replica 3, 01 12 2026.txt`, logs en `logs_servidores_K_r3/`.
- Inicio del tramo en t = 452.3 s; termina con «Fin de la corrida K: 690 s». Caudal medio 301.8 L/h; T inlet 20.46 °C; T amb 21.83 °C.
- Corriente del transmisor (media desde los 25 s de la etapa, calibración del 27-11) frente al medidor DIN:

| | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| Sola: transmisor / DIN (A) | 9.59 / 9.53 | 9.02 / 9.06 | 9.40 / 9.45 | 11.51 / 9.04 |
| Sola: diferencia | +0.7 % | −0.4 % | −0.5 % | +27.3 % |
| Las 4: transmisor / DIN (A) | 8.88 / 8.81 | 8.35 / 8.30 | 8.68 / 8.61 | 9.37 / 8.46 |
| Las 4: diferencia | +0.8 % | +0.6 % | +0.8 % | +10.7 % |

- **Criterio no cumplido** (2 de 8 comparaciones fuera del 5 %, ambas de R4). R1–R3 dentro del 0.8 %.
- La lectura de R4 no tiene un error de escala: con R4 encendida, el canal (AI2) salta entre 1 y 1000 cuentas de una muestra a otra (DE ≈ 10 A). Con R4 apagada lee 2–4 cuentas, estable. El medidor DIN indica 9.04 A, así que R4 calienta en forma normal y la falla es de la medición. Es la misma falla de la P réplica 1, intento 1 (2026-11-30).
- En la PS réplica 2 (2026-11-30, hasta ≈ 15:30) el canal estaba bien: 1383 muestras con R4 encendida, mediana 333 cuentas (p5–p95: 322–344), ninguna en 0 ni en fondo de escala. La intervención del 30-11 no fue permanente; la causa probable sigue siendo un contacto intermitente en el canal de R4.

### Intervención en el canal de corriente de R4 y prueba de diagnóstico (antes de las 08:50)

- El autor ajustó las conexiones del sensor de corriente 4.
- `prueba_resistencia_corriente.py 4` a las 08:50 (`pruebas_resistencia_2026-12-01/R4_08-50-52`): encendida, desde los 25 s, media 9.13 A, DE 0.042 A (9.00–9.19), 0 lecturas en 0 o fondo de escala de 337. Curva de subida y bajada suave, la del filtro RC.

### K réplica 4 (08:55, P5 v1.6, commit `7f4dea1`): no cumple por una comparación de R4

- Archivos: `P5v1.6_K_r4_run_18_Test_taken_at_2026-12-01_08-55-21_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_K_r4.txt`, lecturas de los medidores DIN en `prueba K replica 4, 01 12 2026.txt` (escritas, no grabadas), logs en `logs_servidores_K_r4/`.
- Inicio del tramo en t = 315.2 s; termina con «Fin de la corrida K: 690 s». Caudal medio 305.4 L/h; T inlet 20.51 °C; T amb 22.46 °C. Ninguna lectura de corriente en 0 ni en fondo de escala.

| | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| Sola: transmisor / DIN (A) | 9.53 / 9.54 | 9.02 / 9.06 | 9.42 / 9.52 | 9.09 / 9.13 |
| Sola: diferencia | −0.2 % | −0.4 % | −1.0 % | −0.4 % |
| Las 4: transmisor / DIN (A) | 8.88 / 8.86 | 8.32 / 8.32 | 8.69 / 8.66 | 8.47 / 8.98 |
| Las 4: diferencia | +0.2 % | 0.0 % | +0.4 % | **−5.7 %** |

- **Criterio no cumplido** (1 de 8 comparaciones fuera del 5 %: R4 con las 4 encendidas). El canal de R4 quedó reparado: es estable en las dos etapas (DE 0.02 y 0.04 A).
- Observaciones sobre la comparación fallida, que no cambian el resultado:
  - El transmisor de R4 se mantiene entre 8.40 y 8.61 A durante toda la etapa con las 4 encendidas; nunca se acerca a 8.98 A.
  - De la etapa sola a la de las 4, el transmisor baja 0.62 A en R4 y 0.65–0.73 A en R1–R3. Según el medidor DIN, R4 bajaría solo 0.15 A y su tensión solo 5 V (R1–R3: 10–12 V).
  - En la K réplica 3, con tensiones casi iguales en R1–R3 (215, 205 y 207 V frente a 215, 205 y 208 V hoy), el medidor de R4 marcó 215 V y 8.46 A con las 4 encendidas; hoy marca 219 V y 8.98 A.
  - Esto apunta a una lectura del medidor DIN de R4 tomada fuera de la etapa o mal anotada, pero no está demostrado: las lecturas se escribieron y no quedó grabación.

### Decisión del autor sobre la repetición de K `[AUTOR, 2026-12-01]`

K réplica 5 se corre **sin recalibrar**, con la calibración del 27-11. El §2.1 de P5 dice que, si K no cumple, «se recalibra ese día y se repite K». La recalibración corrige un error de escala, y aquí no se observa ninguno:
- K réplica 3 falló por una falta de continuidad en el canal de R4, ya reparada.
- En K réplica 4, 7 de 8 comparaciones están entre −1.0 % y +0.4 %, y la prueba de R4 dio 9.13 A frente a 9.13 A del medidor DIN.
- La única comparación fallida apunta a la lectura del medidor DIN de R4, no al transmisor.

Es una interpretación del texto congelado: el criterio de K (8 comparaciones dentro del 5 %) y la regla de no correr el E-set hasta que K cumpla no cambian, y no se emite una nueva versión de P5. Si K réplica 5 no cumple, se recalibra según el texto. Las lecturas del medidor DIN de K réplica 5 se respaldan con foto o grabación.

### K réplica 5 (09:23, P5 v1.6, commit `091ad02`): **cumple**

- Archivos: `P5v1.6_K_r5_run_18_Test_taken_at_2026-12-01_09-23-48_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_K_r5.txt`, lecturas de los medidores DIN (grabadas y transcritas) en `prueba K replica 5, 01 12 2026.txt`, logs en `logs_servidores_K_r5/`.
- Inicio del tramo en t = 316.2 s; termina con «Fin de la corrida K: 690 s». Caudal medio 301.8 L/h; T inlet 20.60 °C; T amb 22.52 °C. Sin recalibrar (calibración del 27-11).

| | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| Sola: transmisor / DIN (A) | 9.59 / 9.55 | 9.01 / 9.02 | 9.50 / 9.48 | 9.08 / 9.16 |
| Sola: diferencia | +0.4 % | −0.1 % | +0.2 % | −0.9 % |
| Las 4: transmisor / DIN (A) | 8.83 / 8.83 | 8.30 / 8.21 | 8.67 / 8.64 | 8.42 / 8.46 |
| Las 4: diferencia | 0.0 % | +1.1 % | +0.3 % | −0.4 % |

- **Criterio cumplido** (8 de 8 dentro del 5 %; máximo 1.1 %). Se pueden correr corridas del E-set hoy.
- Con R4 sola, el canal de R4 es más ruidoso de lo habitual: DE 0.24 A, 8.69–9.64 A (326–369 cuentas), y la subida no es tan suave como la del filtro RC. En la prueba de diagnóstico de las 08:50 la DE fue 0.04 A, y con las 4 encendidas en esta misma K es 0.04 A. Ninguna lectura en 0 ni en fondo de escala. No afecta el criterio, pero el contacto del canal de R4 puede seguir siendo marginal: se revisa en los datos de NL.
- `server_flow_measurement.log`: a las 09:40:31 (t_corrida ≈ 667 s, etapa final apagada) falló una lectura de caudal por Modbus (`ModbusIOException`). El servidor se reconectó y recuperó la lectura en 3 s, sin que actuara el vigilante: es la recuperación agregada en `9eba2d8`.

### Pruebas de los cuatro canales de corriente (11:16–11:23)

- `prueba_resistencia_corriente.py` con cada resistencia, antes de NL (`pruebas_resistencia_2026-12-01/R{1..4}_11-*`). Corriente encendida desde los 25 s: R1 9.40 A (DE 0.10), R2 8.97 A (DE 0.03), R3 9.45 A (DE 0.04), R4 9.15 A (DE 0.02). Ninguna lectura en 0 ni en fondo de escala.

### NL réplica 1, intento 1 (11:25, P5 v1.6, commit `8279c4b`): **INV**, causa física (red eléctrica)

- Archivos: `P5v1.6_NL_r1_run_18_Test_taken_at_2026-12-01_11-25-32_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_NL_r1_intento1.txt`, logs en `logs_servidores_NL_r1_intento1/`.
- Inicio del tramo en t = 399.9 s, a las 11:32:12 (turno de las 11:30). T inlet al inicio 20.74 °C (≤ 23 °C).
- A las ≈ 12:59:45 (t_corrida ≈ 5250 s, en la meseta encendida del bloque de 400 L/h) se conectó una herramienta eléctrica en la misma red con las 4 resistencias encendidas, y las protecciones de la red cortaron la alimentación del banco (relato del autor). En los últimos 20 s registrados las 4 corrientes bajan ≈ 2 %. El LOGO dejó de responder: `main_control_rec.py` se detuvo con «ERROR EN EL LAZO» (`ModbusIOException` al leer la válvula solenoide). La rutina de apagado no pudo escribir en el LOGO, que ya estaba sin alimentación; no hay línea «Client stopped by user».
- Antes, el servidor de caudal tuvo 3 errores de lectura Modbus aislados (12:37:37, 12:37:49 y 12:59:49), recuperados en 3 s los dos primeros.
- Hasta el corte: muestreo de 2.22 s (mediana), un hueco de 5.8 s; máscara sin discrepancias; T1–T4 máx. 40.1 °C. Canal de R4 estable en las dos mesetas encendidas (DE 0.02 y 0.06 A, sin lecturas en 0 ni en fondo de escala).
- **INV por V4**: faltan las ventanas [5700, 6000) s del bloque de 400 L/h y las tres del bloque de 300 L/h. La corrida se descarta completa del E-set. No se calculan K ni el cociente con estos datos. Por decisión del autor, este intento **no consume N** (ver más abajo).
- Observación previa al corte, sin efecto en la validez: con comando de 400 L/h, el caudal registrado (`Flow1`, que es el sensor `flow3`) promedia 379 L/h y el sensor `flow4` 410 L/h; con 200 L/h, 199 y 207 L/h. La misma diferencia aparece en la PS réplica 2 con comando ≥ 395 L/h (377 y 404 L/h). Los dos caudalímetros difieren ≈ 4 % a 200 L/h y ≈ 8 % a 400 L/h.

### Decisión del autor sobre N `[AUTOR, 2026-12-01]`

Antes de NL el autor decidió mantener N = 1 y no subirlo para NL (la metodología no admite modificar N tras una corrida INV, y la campaña tiene la K réplica 1 INV del 27-11).

### Decisión del autor: la interrupción de NL no consume N `[AUTOR, 2026-12-01: opción A]`

- El intento 1 de NL se interrumpió por la pérdida de alimentación del laboratorio, causada por una carga ajena al banco: una herramienta conectada al mismo circuito. Según el autor, el circuito queda al límite con las 4 resistencias encendidas (≈ 4.9 kW, ≈ 22–23 A a 220 V), y cualquier carga adicional activa las protecciones.
- El autor decide que este intento **no consume N**. NL conserva su reintento (N = 1).
- **Desviación declarada:** la metodología (sección P5, retorno INV) establece que toda corrida INV consume un intento de N, sin excepción por causa externa, y que N no puede modificarse tras una INV. La decisión se aparta de esa regla y se informa en el artículo junto con la corrida interrumpida.
- Se consideró una alternativa (opción B): aplicar la excepción solo desde la v1.7, contando el intento de hoy. El autor eligió la opción A.
- El riesgo afecta a todas las corridas del E-set, no solo a NL. Tiempo con 3 y con 4 resistencias encendidas por máscara: A 1418 y 246 s; B 1384 y 764 s; C 1311 y 120 s.

## 2026-12-02

### K réplica 6 (07:36, P5 v1.7, commit `64f5041`): **cumple**

- Archivos: `P5v1.7_K_r6_run_18_Test_taken_at_2026-12-02_07-36-04_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_K_r6.txt`, lecturas de los medidores DIN (grabadas y transcritas) en `prueba K replica 6, 02 12 2026.txt`, logs en `logs_servidores_K_r6/`.
- Inicio del tramo en t = 459.5 s; termina con «Fin de la corrida K: 690 s». Caudal medio 302.5 L/h; T inlet 20.12 °C; T amb 21.75 °C. Muestreo de 2.16 s (mediana), máximo 2.84 s. Sin recalibrar (calibración del 27-11).

| | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| Sola: transmisor / DIN (A) | 9.45 / 9.32 | 8.91 / 8.97 | 9.38 / 9.43 | 9.12 / 9.10 |
| Sola: diferencia | +1.4 % | −0.6 % | −0.5 % | +0.2 % |
| Las 4: transmisor / DIN (A) | 8.80 / 8.78 | 8.29 / 8.25 | 8.63 / 8.55 | 8.43 / 8.45 |
| Las 4: diferencia | +0.3 % | +0.5 % | +1.0 % | −0.2 % |

- **Criterio cumplido** (8 de 8 dentro del 5 %; máximo 1.4 %). Se pueden correr corridas del E-set hoy.
- Los cuatro canales son estables en las dos etapas (DE 0.02–0.04 A), sin lecturas en 0 ni en fondo de escala. El canal de R4 sola tiene DE 0.03 A (en K réplica 5 fue 0.24 A).
- Logs: sin errores en los servidores de caudal y PWM. El servidor de válvulas termina con el `TypeError` de apagado ya conocido (PS réplica 2), sin efecto en los datos.

### NL200 réplica 1 (08:04, P5 v1.7, commit `d2e41c7`): completa, válida

- Archivos: `P5v1.7_NL200_r1_run_18_Test_taken_at_2026-12-02_08-04-08_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_NL200_r1.txt`, logs en `logs_servidores_NL200_r1/`.
- Reposo de 320 s a 300 L/h. Inicio del tramo a las 08:09:42 (t = 333.8 s). T inlet al inicio 20.04 °C (≤ 23 °C); T amb 21.85 °C. Termina con «Fin de la corrida NL200: 3600 s».
- Validez: muestreo de 2.22 s (mediana), máximo 3.05 s, sin huecos; máscara sin discrepancias; consigna de caudal 200 L/h en todo el tramo (solo la muestra de t = 0 conserva los 300 L/h del reposo); 0 muestras excluidas por §3 tras los 900 s; T1–T4 máx. 40.14 °C (< 48 °C). Sin errores en los servidores de caudal y PWM; el de válvulas termina con el `TypeError` de apagado ya conocido.
- Canal de R4 estable en la meseta encendida (DE 0.05 A), sin lecturas en 0 ni en fondo de escala, igual que R1–R3 (DE 0.04–0.05 A).

| Ventana (s del bloque) | n | T4 (°C) | Q̄ (kW) | T inlet (°C) | T amb (°C) | Flow1 / flow4 (L/h) | T4 − T inlet (°C) |
|---|---|---|---|---|---|---|---|
| Apagada 1 [900, 1200) | 136 | 20.292 | 0 | 20.704 | 22.25 | 194.9 / 200.0 | −0.41 |
| Encendida [2100, 2400) | 136 | 40.025 | 4.940 | 21.592 | 22.95 | 188.3 / 194.5 | 18.43 |
| Apagada 2 [3300, 3600) | 136 | 20.737 | 0 | 21.620 | 22.82 | 197.1 / 205.2 | −0.88 |

- Estimación del bloque (§5.5): ΔQ = 4.940 kW; K_enc = 3.994 °C/kW, K_apag = 3.904 °C/kW; **K(200) = 3.949 °C/kW**, u_esc = 0.045, u_ruido = 0.015, **u(K) = 0.047 °C/kW**. Diferencias de T inlet media entre ventanas: +0.89 °C (enc − apag1), +0.03 °C (apag2 − enc), +0.92 °C (apag2 − apag1). C7 se evalúa con las tres partes.
- Observaciones informativas, que no entran en C7:
  - Desfase a potencia cero T4 − T inlet: −0.41 y −0.88 °C.
  - Con la consigna fija en 200 L/h, el caudal registrado baja en la meseta encendida (Flow1 188 frente a 195–197 L/h apagada).

### NL400 réplica 1 (09:11, P5 v1.7, commit `b42e906`): completa, válida

- Archivos: `P5v1.7_NL400_r1_run_18_Test_taken_at_2026-12-02_09-11-22_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_NL400_r1.txt`, logs en `logs_servidores_NL400_r1/`.
- Reposo de 416 s a 300 L/h. Inicio del tramo a las 09:18:32 (t = 430.4 s). T inlet al inicio 21.39 °C (≤ 23 °C); T amb 22.76 °C. Termina con «Fin de la corrida NL400: 3600 s».
- Validez:
  - Muestreo de 2.19 s (mediana), máximo 2.48 s, sin huecos.
  - Consigna de caudal 400 L/h en todo el tramo (solo la muestra de t = 0 conserva los 300 L/h del reposo).
  - Máscara: una muestra en t = 2401.8 s registra R1–R2 apagadas y R3–R4 aún encendidas. Es la muestra del cambio 1 → 0 tomada mientras se escribían las bobinas; la siguiente ya está toda apagada. Queda fuera de las ventanas.
  - Exclusiones de §3 tras los 900 s: 4 de 1228 muestras (0.3 %), todas en la ventana apagada 2 con Flow1 = 422.5 L/h (> 420 L/h, regla de saturación). La ventana pierde 4 de 137 (2.9 % < 5 %): no hay INV por V4.
  - T1–T4 máx. 29.89 °C. Sin errores en los servidores de caudal y PWM; el de válvulas termina con el `TypeError` de apagado ya conocido.
- Canales de corriente estables en la meseta encendida (DE 0.03–0.05 A; R4 0.05 A), sin lecturas en 0 ni en fondo de escala.

| Ventana (s del bloque) | n | T4 (°C) | Q̄ (kW) | T inlet (°C) | T amb (°C) | Flow1 / flow4 (L/h) | T4 − T inlet (°C) |
|---|---|---|---|---|---|---|---|
| Apagada 1 [900, 1200) | 137 | 19.803 | 0 | 21.054 | 22.84 | 390.3 / 416.5 | −1.25 |
| Encendida [2100, 2400) | 137 | 29.541 | 5.004 | 20.815 | 23.14 | 388.8 / 415.5 | 8.73 |
| Apagada 2 [3300, 3600) | 133 | 19.140 | 0 | 20.281 | 22.97 | 398.3 / 428.9 | −1.14 |

- Estimación del bloque (§5.5): ΔQ = 5.004 kW; K_enc = 1.946 °C/kW, K_apag = 2.079 °C/kW; **K(400) = 2.012 °C/kW**, u_esc = 0.066, u_ruido = 0.007, **u(K) = 0.067 °C/kW**. Diferencias de T inlet media entre ventanas: −0.24 °C (enc − apag1), −0.53 °C (apag2 − enc), −0.77 °C (apag2 − apag1). T inlet baja durante el bloque (en NL200 subió); la asimetría K_enc/K_apag es mayor que en NL200 y queda en u_esc. C7 se evalúa con las tres partes.
- Observaciones informativas, que no entran en C7:
  - Desfase a potencia cero T4 − T inlet: −1.25 y −1.14 °C (en NL200, −0.41 y −0.88 °C).
  - Con comando de 400 L/h, Flow1 da 389–398 L/h y flow4 416–429 L/h (≈ 7 %).
  - Flow1 se registra en pasos de ≈ 23.5 L/h (375.6, 399.0, 422.5…), así que con comando de 400 L/h una lectura un paso arriba ya supera los 420 L/h de §3. Es un riesgo de V4 para las corridas con mucho tiempo a 400 L/h (IP, VB, VC), aunque bajo: con comando ≥ 395 L/h tras los 900 s, ninguna muestra superó 420 L/h en la PS réplica 2 (166) ni en el intento 1 de NL (737), y aquí 4 de 1228.

### NL300 réplica 1 (10:20, P5 v1.7, commit `0ac97c8`): completa, válida

- Archivos: `P5v1.7_NL300_r1_run_18_Test_taken_at_2026-12-02_10-20-19_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_NL300_r1.txt`, logs en `logs_servidores_NL300_r1/`.
- Reposo de 301 s a 300 L/h. Inicio del tramo a las 10:25:34 (t = 315.2 s). T inlet al inicio 20.20 °C (≤ 23 °C); T amb 22.89 °C. Termina con «Fin de la corrida NL300: 3600 s».
- Validez:
  - Muestreo de 2.22 s (mediana), máximo 2.57 s, sin huecos.
  - Consigna de caudal 300 L/h en todo el tramo.
  - Máscara: una muestra en t = 2400.1 s registra R1–R3 apagadas y R4 aún encendida; es la muestra del cambio 1 → 0, como en NL400, y queda fuera de las ventanas.
  - Exclusiones de §3 tras los 900 s: 0 de 1208.
  - T1–T4 máx. 31.99 °C. Sin errores en los servidores de caudal y PWM; el de válvulas termina con el `TypeError` de apagado ya conocido.
- Canales de corriente en la meseta encendida sin lecturas en 0 ni en fondo de escala. La DE es mayor que en NL200 y NL400 en los cuatro canales por igual (0.07–0.10 A; R4 0.09 A), y Q̄ es menor (4.82 frente a 4.94 y 5.00 kW): apunta a variación de la tensión de red, no al canal de R4.

| Ventana (s del bloque) | n | T4 (°C) | Q̄ (kW) | T inlet (°C) | T amb (°C) | Flow1 / flow4 (L/h) | T4 − T inlet (°C) |
|---|---|---|---|---|---|---|---|
| Apagada 1 [900, 1200) | 136 | 19.040 | 0 | 20.226 | 23.01 | 305.0 / 319.1 | −1.19 |
| Encendida [2100, 2400) | 134 | 31.732 | 4.816 | 20.172 | 23.14 | 295.3 / 306.9 | 11.56 |
| Apagada 2 [3300, 3600) | 135 | 18.999 | 0 | 20.186 | 23.17 | 303.4 / 317.8 | −1.19 |

- Estimación del bloque (§5.5): ΔQ = 4.816 kW; K_enc = 2.635 °C/kW, K_apag = 2.644 °C/kW; **K(300) = 2.640 °C/kW**, u_esc = 0.004, u_ruido = 0.017, **u(K) = 0.018 °C/kW**. Diferencias de T inlet media entre ventanas: −0.05 °C (enc − apag1), +0.01 °C (apag2 − enc), −0.04 °C (apag2 − apag1).

### Evaluación de C7 (§5.5), NL200 + NL400 + NL300 del 02-12

- Las tres partes son réplica 1, del mismo día y en el orden sorteado (200 → 400 → 300), con K r6 cumplida antes. Cálculo con `campana/analisis_bloque_nl.py` sobre los CSV de `crudos/`.

| Bloque | Inicio | T inlet inicial (°C) | K_enc (°C/kW) | K_apag (°C/kW) | K_b (°C/kW) | u(K_b) (°C/kW) |
|---|---|---|---|---|---|---|
| 200 L/h | 08:09:42 | 20.04 | 3.994 | 3.904 | 3.949 | 0.047 |
| 400 L/h | 09:18:32 | 21.39 | 1.946 | 2.079 | 2.012 | 0.067 |
| 300 L/h | 10:25:34 | 20.20 | 2.635 | 2.644 | 2.640 | 0.018 |

- **R = K(200)/K(400) = 1.963**, u(R) = 0.069, **U = 0.138** (k = 2); intervalo **[1.824, 2.101]**.
- **K decreciente:** K(200) > K(300) > K(400) (3.949 > 2.640 > 2.012). Las dos diferencias quedan fuera de ±2·u: 200 − 300 = 1.310 (2u = 0.101) y 300 − 400 = 0.627 (2u = 0.138).
- **Resultado según la regla de C7 (§5): sostenido.** Límite inferior R − U = 1.824 > 1.5 y K decreciente. El intervalo contiene el 2 de la hipótesis sin pérdidas (R + U = 2.101): el resultado es compatible con el término bilineal y con pérdidas al ambiente pequeñas.
- T1–T4 máx. de los tres bloques: 40.14 °C (NL200).
- Desfase a potencia cero T4 − T inlet (informativo): NL200 −0.41 / −0.88 °C; NL400 −1.25 / −1.14 °C; NL300 −1.19 / −1.19 °C.
- Informativo, no entra en C7: con Flow1 medio de la meseta encendida y ṁ·cp sin pérdidas, K medido / K ideal = 0.86 (200), 0.90 (300) y 0.91 (400). Es más que el ≈ 80 % del reposo de las pilotos, y el cociente varía poco con el caudal, como un error de escala común (§5.5, riesgo conocido); la causa sigue sin demostrar.
- Desviaciones que se informan junto con C7 (§8): el intento 1 de NL del 01-12 (INV por corte externo) no consumió N, y NL se dividió en tres corridas (v1.7).

### Sorteo del orden de IS e IP (11:40, antes de correrlas)

- `random.Random(20261110).sample(["IS", "IP"], 2)` con Python 3, semilla `SEMILLA_BASE + 6` de `campana/generar_senales.py` (las semillas +0 a +5 ya están usadas). Resultado: **IP y luego IS**.
- La K del día es la réplica 6 (07:36, cumple), así que no se repite K antes de IP e IS (§2.1: K al inicio de cada día de campaña).

### IP réplica 1, intento 1 (02-12, tarde): **INV por corte externo** (§7.1)

- Interrumpida por pérdida de alimentación del laboratorio; datos no conservados. No se calcula nada. Se repite el 03-12 tras K r7.
- Causa anotada por el autor el 02-12: el banco perdió la alimentación por una carga ajena al banco. Se aplica §7.1: **no consume N**; interrupción por corte externo 1 de 3 de IP.
- Corrección: no se repitió el 03-12, sino el mismo 02-12 a las 14:24 (intento 2, más abajo), con la K réplica 6 de la mañana vigente.

### IP réplica 1, intento 2 (14:24, P5 v1.7, commit `7c8c983`): completa, válida

- Archivos: `P5v1.7_IP_r1_run_18_Test_taken_at_2026-12-02_14-24-01_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_IP_r1.txt` (copia del autor, `output de corrida IP réplica 1.txt`), logs en `logs_servidores_IP_r1/`. Primera de las dos según el sorteo (IP → IS). K del día: réplica 6 (cumple).
- Reposo de 467 s a 300 L/h; pendiente de T4 en los 300 s previos 0.049 °C/min (< 0.05, V2). Inicio del tramo a las 14:31:48; termina a las 16:11:46 con «Fin de la corrida IP: 6000 s».
- **T0 al inicio 20.52 °C**; T amb al inicio 23.35 °C; **T amb media del tramo 23.74 °C** (tras los 900 s, 23.79 °C).
- Validez:
  - Muestreo de 2.24 s (mediana), máximo 3.00 s, sin huecos.
  - Consigna de caudal igual a `comando_IP.csv` en todas las muestras, admitiendo el desfase de muestreo (≤ 4 s); solo la muestra de t = 0 conserva los 300 L/h del reposo (V1 exige más de 1 muestra seguida).
  - Máscara A: una muestra en t = 3179.8 s, en el cambio a las 4 encendidas, registrada mientras se escribían las bobinas.
  - Exclusiones de §3 tras los 900 s: 0 de 2265. Ninguna lectura de Flow1 sobre 420 L/h. **Muestras útiles: 2265.**
  - T1–T4 máx. 36.30 °C. Potencia total máx. 4.92 kW. Sin errores en los servidores de caudal y PWM; el de válvulas termina con el `TypeError` de apagado.
- Canales de corriente sin lecturas en 0 ni en fondo de escala. Los mínimos de ≈ 2.3 A con resistencia encendida son las primeras muestras tras cada encendido (subida del filtro RC, τ ≈ 5 s; §1.1).
- Con comando de 400 L/h (tras 900 s), Flow1 promedia 370 L/h y flow4 389 L/h; incluye las transiciones de la PRBS.

### IS: lanzamiento abortado en el reposo (16:30)

- `main_control_rec.py` lanzado a las 16:30:12 con IS réplica 1. A los 16.5 s, todavía en reposo (sin tramo de ensayo), el vigilante de servidores detuvo la corrida: `server_reg_valve_1.py` terminó con código 1 (`output_IS_r1.txt`, primeras líneas). El script apagó resistencias y bomba. Se relanzó a las 16:31:15.
- El log de ese servidor (`P5v1.7_IS_r1_2026-12-02_16-30-12_server_reg_valve_1.log`) y el CSV de ese lanzamiento no se sincronizaron. La línea 901 de `server_reg_valve_1.py` (`len(data_valv3)`) es la del `TypeError` que hasta ahora aparecía solo al apagar: probablemente el mismo error ocurrió al arrancar.
- **Decisión del autor** `[AUTOR, 2026-12-02]`: no es un intento de IS, porque el tramo no empezó (no hay datos del ensayo ni se cumplió V2) y la causa es de adquisición. No consume N.

### IS réplica 1 (16:31, P5 v1.7, commit `5a97e5d`): completa, válida

- Archivos: `P5v1.7_IS_r1_run_18_Test_taken_at_2026-12-02_16-31-15_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_IS_r1.txt` (incluye el lanzamiento abortado), logs en `logs_servidores_IS_r1/`.
- Reposo de 341 s a 300 L/h; pendiente de T4 en los 300 s previos 0.034 °C/min (V2). Inicio del tramo a las 16:36:56, 25 min después del fin de IP; termina a las **18:16:55** con «Fin de la corrida IS: 6000 s».
- **T0 al inicio 21.23 °C**; T amb al inicio 23.82 °C; **T amb media del tramo 24.14 °C** (tras los 900 s, 24.19 °C).
- Validez:
  - Muestreo de 2.22 s (mediana), máximo 3.44 s, sin huecos.
  - Consigna de caudal igual a `comando_IS.csv` en todas las muestras, admitiendo el desfase de muestreo (≤ 4 s) en las rampas; solo la muestra de t = 0 conserva los 300 L/h del reposo (el escalón 300 → 250 L/h declarado en §2.4).
  - Máscara A sin discrepancias.
  - Exclusiones de §3 tras los 900 s: 0 de 2283. **Muestras útiles: 2283.**
  - T1–T4 máx. 33.66 °C. Potencia total máx. 5.16 kW. Sin errores en los servidores de caudal y PWM; el de válvulas termina con el `TypeError` de apagado.
- Canales de corriente sin lecturas en 0 ni en fondo de escala.

### Paridad IP–IS (§6, V3)

| | IP | IS | Diferencia | Tolerancia | |
|---|---|---|---|---|---|
| T0 al inicio (°C) | 20.52 | 21.23 | 0.72 | ≤ 1 | cumple |
| T amb media del tramo (°C) | 23.74 | 24.14 | 0.40 | ≤ 3 | cumple |
| Muestras útiles (PA6) | 2265 | 2283 | 0.79 % | ≤ 1 % | cumple |

- Misma máscara A (mismo archivo), mismo día, mismo script (meta con commits `7c8c983` y `5a97e5d`, que solo difieren en `CORRIDA_P5` y en la copia del output).
- Margen de T0: 0.28 °C. Margen de PA6: 0.21 puntos porcentuales.

### Horario de IS `[AUTOR, 2026-12-02]`

- §2.4 (v1.7): «Toda corrida del E-set, con su reposo, se desarrolla dentro de esa ventana» (07:30–18:00). IS terminó a las 18:16:55, 17 min después del cierre.
- No es una compuerta de validez (V1–V4) y la paridad, que es lo que el horario busca proteger (§2.4), se cumple. **Decisión del autor:** se registra como desviación del protocolo (§2.4), sin INV, y se informa en el artículo.

## 2026-12-03

### P5 v1.8 congelada (commit `b5340b8`)

- T ambiente pasa a entrada medida del bilineal y se restan los desfases b_i fijados con las 6 ventanas sin potencia de NL (§5.0, §5.6). Cambia solo la construcción de los modelos; ninguna corrida se repite. Validación (VB, VC) sin correr ni abrir.

### Modelos congelados `[AUTOR, 2026-12-03]` (§5.0)

- Código: `campana/estimar_modelos.py`, SHA-256 `7e2e8dadbf265efebbedd2de2cd72c66977ab3228182544d082eb8779751c2a6` (commit `b5340b8`). Estimación completa: 91 retardos, 10 inicios (semilla 20261111), 200 remuestreos (semilla 20261112).
- Resultado: `campana/modelos/estimacion.json`, SHA-256 `d0299c0468419bb24e9c5f2a135acae4436cde4e1c6dd58e79c5901d3e83612b`.
- Datos: IS r1 `ccc27d76…f03b9d1`, IP r1 `0df1a160…f02e42f` (SHA completos en el JSON); b_i desde NL200, NL400 y NL300 r1.
- Desde aquí ningún modelo se reajusta. Los datos de validación no se han adquirido.

| | bilineal-suave (IS) | bilineal-PRBS (IP) |
|---|---|---|
| Retardo global d | 30.8 s | 28.6 s |
| C1 / C2 / C3 / C4 (kJ/K) | 13.6 / 7.0 / 11.8 / 9.5 | 12.0 / 7.8 / 11.8 / 10.0 |
| g1 / g2 / g3 / g4 | 0.55 / 1.00 / 0.73 / 0.82 | 0.68 / 1.01 / 0.85 / 0.85 |
| h1–h4 | en cota 0 | en cota 0 |
| RMSE T1–T4 / T4 (identificación) | 0.785 / 0.723 °C | 0.633 / 0.654 °C |

- FOPDT-PRBS (punto de operación de IP: 303.8 L/h, T4 = 27.34 °C): K_caudal = −0.0275 °C/(L/h), τ = 107 s, retardo 24.2 s; K_Q1–Q4 = 1.90 / 2.71 / 2.54 / 2.72 °C/kW, τ = 16 / 51 / 54 / 12 s, retardos 123.2 / 94.6 / 37.4 / 19.8 s. Ningún parámetro en cota. RMSE T4 (identificación) 0.804 °C.
- Observaciones:
  - Se repite el riesgo declarado en §5.0: h_i en la cota de 0 en las cuatro etapas y ambas ramas; el déficit del balance queda en g_i. Se informa que las pérdidas al ambiente no son identificables en IS e IP.
  - g2 ≈ 1.0, con IC 95 % hasta 1.22 (suave) y 1.24 (PRBS). Compatible con la discrepancia de instrumentos del circuito de R2 (§1, L5); no demostrado.
  - g1 difiere entre ramas: IC 0.40–0.59 (suave) y 0.59–0.70 (PRBS).

## 2026-12-06

Primer día de validación (VB, VC). Días previstos: 06-12 (tarde), 07-12 y 08-12 (mañanas), consecutivos según §2.4. Prefijo de archivos `P5v1.8_` desde el commit `d35b92a` de `banco-control-identificacion`.

### K réplica 7 (11:26, P5 v1.8, commit `d35b92a`): **cumple, con perillas desplazadas**

- Archivos: `P5v1.8_K_r7_run_18_Test_taken_at_2026-12-06_11-26-21_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_K_r7.txt` (de `output.txt`, commit `abbed47` del banco), lecturas de los medidores DIN en `prueba K replica 7, 06 12 2026.txt`, logs en `logs_servidores_K_r7/`.
- Inicio del tramo a las 11:33:49 (t = 447.6 s); termina con «Fin de la corrida K: 690 s». Caudal medio 300.3 L/h; T inlet 21.30 °C; T amb 22.47 °C. Muestreo de 2.19 s (mediana), máximo 2.73 s. Sin recalibrar (calibración del 27-11).

| | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| Sola: transmisor / DIN (A) | 9.27 / 9.21 | 7.79 / 7.78 | 9.00 / 9.07 | 8.40 / 8.50 |
| Sola: diferencia | +0.6 % | +0.1 % | −0.7 % | −1.1 % |
| Las 4: transmisor / DIN (A) | 8.66 / 8.64 | 7.17 / 7.12 | 8.26 / 8.33 | 7.70 / 7.84 |
| Las 4: diferencia | +0.3 % | +0.7 % | −0.9 % | −1.8 % |

- **Criterio cumplido** (8 de 8 dentro del 5 %; máximo 1.8 %).
- **Perillas desplazadas.** Con la misma tensión que en K r6 (215–224 V con cada resistencia sola), la corriente DIN con cada resistencia sola bajó respecto de K r6: R1 −1 %, **R2 −13 %**, R3 −4 %, R4 −7 %. Potencia total con las 4 encendidas ≈ 4.4 kW frente a ≈ 5.1 kW en K r6. Causa probable anotada por el autor: alguien movió las perillas de los reguladores de fase. §1.1 limita la calibración a la posición de las perillas del 27-11, así que **K r7 no habilita corridas del E-set**. Las perillas se devolvieron a la posición de K r6, con objetivo en cuentas N = N0 + S·I a partir de las corrientes de K r6 con las 4 encendidas (≈ 333 / 360 / 339 / 323), y se repitió K (réplica 8).
- Canales estables (DE 0.01–0.03 A), sin lecturas en 0 ni en fondo de escala; con la resistencia apagada, ≤ 7 cuentas tras asentar el filtro RC.
- Lectura DIN dudosa, que no entra en el criterio: R1 sola 1.15 kW, cuando I²·R ≈ 1.46 kW (posible error de lectura de «1.5»).
- Logs: sin errores en caudal y PWM; válvulas termina con el `TypeError` de apagado ya conocido (línea 901).

### K réplica 8 (12:04, P5 v1.8, commit `abbed47`): **cumple** — K del día

- Archivos: `P5v1.8_K_r8_run_18_Test_taken_at_2026-12-06_12-04-59_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_K_r8.txt` (de `output.txt`, commit `bcda362` del banco), lecturas DIN en `prueba K replica 8, 06 12 2026.txt`, logs en `logs_servidores_K_r8/`.
- Corrida tras devolver las perillas a la posición de K r6. Inicio del tramo a las 12:13:47 (t = 527.2 s); termina con «Fin de la corrida K: 690 s». Caudal medio 301.8 L/h; T inlet 21.28 °C; T amb 23.05 °C. Muestreo de 2.17 s (mediana), máximo 2.50 s. Sin recalibrar (calibración del 27-11).

| | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| Sola: transmisor / DIN (A) | 9.69 / 9.50 | 8.98 / 8.99 | 9.41 / 9.34 | 9.13 / 9.12 |
| Sola: diferencia | +2.0 % | −0.2 % | +0.7 % | +0.1 % |
| Las 4: transmisor / DIN (A) | 9.06 / 8.88 | 8.38 / 8.34 | 8.62 / 8.54 | 8.50 / 8.44 |
| Las 4: diferencia | +2.0 % | +0.4 % | +0.9 % | +0.7 % |
| Las 4: transmisor frente a K r6 | +3.0 % | +1.0 % | −0.1 % | +0.8 % |

- **Criterio cumplido** (8 de 8 dentro del 5 %; máximo 2.0 %). Es la K vigente para VB y VC del 06-12.
- Potencia total con las 4 encendidas 5.23 kW frente a 5.11 kW en K r6 (+2.4 %): las condiciones de potencia vuelven a las de IS e IP. R1 quedó algo alta (+3.0 % en corriente con las 4); no se reajusta, porque eso exigiría otra K.
- Canal de R4 sola: DE 0.13 A por la última muestra de la etapa (332 cuentas, ya en bajada); sin ella, plano en 351 cuentas (9.16 A, +0.4 % frente al DIN). Una muestra de 93 cuentas con R4 marcada apagada en t = 420.7 s es la subida registrada antes que el estado (desfase de escritura de bobinas, como en IP). Con la resistencia apagada y asentada, 4–8 cuentas. Sin lecturas en 0 ni en fondo de escala.
- Logs: sin errores en caudal y PWM; válvulas termina con el `TypeError` de apagado ya conocido.
- Clasificación de K r7 y K r8 confirmada por el autor `[AUTOR, 2026-12-06]`.

### VB réplica 1, intento 1 (12:31, P5 v1.8, commit `bcda362`): **INV común, consume N** `[AUTOR, 2026-12-06]`

- Archivos: `P5v1.8_VB_r1_run_18_Test_taken_at_2026-12-06_12-31-30_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_VB_r1_intento1.txt` (de `output.txt`, commit `6266c33` del banco), logs en `logs_servidores_VB_r1_intento1/`. K del día: réplica 8 (cumple).
- Reposo de 539 s (12:31:44 a 12:40:45) con las 4 resistencias encendidas, porque la regla de la v1.8 hacía el reposo en el estado inicial de la máscara y B empieza con las 4 durante 350 s. Tramo desde las 12:40:45.
- A las 12:50:31 (t = 580 s del tramo) el LOGO dejó de responder: `ModbusIOException` al leer la corriente (`main_control_rec.py`, línea 2174), y el script apagó resistencias y bomba. Saltó la protección del laboratorio. El log del servidor de caudal registra el mismo error Modbus a las 12:50:31.
- Carga antes del corte: ≈ 15 min seguidos con las 4 encendidas (≈ 34 A, ≈ 5.1 kW), ≈ 3.5 min con 3 (≈ 26 A) y 2 encendidas (≈ 18 A) en el momento del corte. Es un disparo térmico por calor acumulado, con el disyuntor ya caliente por K r7 y K r8. NL200 aguantó 1200 s con las 4 (33.6 A) el 02-12, de mañana.
- **El operador confirmó que no había otra carga en el circuito.** No se cumple la condición 3 de §7.1: INV común, **consume N**. El próximo intento de VB r1 es el último: si es INV por una causa que no sea un corte externo, NOB a P4 (§7).
- Sus datos no se analizan. Solo se revisaron las fases, los estados de las resistencias, las corrientes y la hora del corte para diagnosticar la causa; también se vio T4 del reposo (23.5 → 33.7 °C). No se calculó ninguna métrica ni se simuló ningún modelo.

### P5 v1.9 congelada `[AUTOR, 2026-12-06]`

- El reposo previo a cada corrida pasa a hacerse con **todas las resistencias apagadas** (§2.4); la máscara se aplica desde t = 0 del tramo. Corrige la causa física de la INV de VB r1 intento 1; no cambia la matriz de corridas, N ni el plan de análisis.
- El FOPDT de la validación parte en régimen permanente con las entradas del reposo (300 L/h, potencias nulas). El efecto del reposo distinto sobre IS e IP (reposo de la v1.8) queda declarado en §2.4.
- v1.8 archivada en `P5_Diseno_v1.8.md`. Código de campaña: commit `4915912` de `banco-control-identificacion` (`VERSION_P5 = "v1.9"`). `estado.json` actualizado.
- Siguiente día de campaña: K r9, VB r1 (intento 2, el último) y VC r1. El 06-12 no quedó ninguna corrida de validación válida, así que los tres días consecutivos de §2.4 cuentan desde ese próximo día.

### VB réplica 1, intento 2 (13:05, P5 v1.9, commit `4915912`): **INV; no consume N (desviación 5)** `[AUTOR, 2026-12-06]`

- Archivos: `P5v1.9_VB_r1_run_18_Test_taken_at_2026-12-06_13-05-44_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_VB_r1_intento2.txt` (de `output.txt`, commit `ead7326` del banco), logs en `logs_servidores_VB_r1_intento2/`. K del día: réplica 8 (cumple). Lanzada 15 min después del disparo del intento 1.
- Reposo de 312 s con todo apagado (v1.9). Tramo desde las 13:11:10.
- A las 14:04:07 (t ≈ 3170 s) el LOGO dejó de responder (`ModbusIOException` en `solenoid_valves_states`, `main_control_rec.py` línea 2235) y el script apagó resistencias y bomba. Saltó otra vez el automático del circuito 1, con R1 y R4 encendidas (≈ 18 A) desde las 13:57:30. Sin carga externa.
- Diagnóstico (solo fases, estados, corrientes y hora del corte; sin métricas ni modelos):
  - Corriente eficaz total del banco en los 20 y 30 min previos al disparo ≈ 21.9 A, igual o menor que la que el laboratorio soportó en IP e IS (21.1–21.6 A sostenidos 100 min) y muy por debajo de NL (≈ 33.6 A durante 1200 s).
  - Los dos disparos del día ocurrieron con R1 y R4 encendidas y ninguna otra. El autor confirmó que hay dos circuitos de 16 A: el 1 con R1, R4, LOGO y bomba, y el 2 con R2 y R3. Saltó el 1 las dos veces.
  - R1 y R4 juntas (total / tramo más largo / máximo en 30 min): A 19 % / 337 s / 35 %; B 45 % / 790 s / 62 %; C 29 % / 456 s / 49 %. Cada par encendido suma ≈ 17–18 A, sobre el nominal de 16 A.
- Por §7.1 era INV común y, con N agotado, NOB a P4. **Decisión del autor: no consume N** (desviación 5, P5 v1.10 §7.3 y §8), con corrección física: una resistencia por circuito. El próximo intento de VB r1 es el último.

### P5 v1.10 congelada `[AUTOR, 2026-12-06]`

- Alimentación (§1.1): circuito 1 (16 A) con R1, LOGO y bomba; circuito 2 (16 A) con R2; R3 y R4 enchufadas con extensiones de 16 A con tierra a dos circuitos distintos (16 A cada uno) del laboratorio contiguo, que tiene tablero propio. El LOGO sigue comandando cada resistencia con su señal de continua al relé de estado sólido; solo cambia el tomacorriente del que el relé toma la alterna.
- K obligatoria tras cualquier cambio en el cableado de potencia, aunque sea el mismo día (§2.1). La próxima es K r9, con el cableado nuevo; registra el cambio de corriente frente a K r6.
- Desviación 5 declarada en §8. v1.9 archivada en `P5_Diseno_v1.9.md`. Código de campaña: commit `ca90b07` de `banco-control-identificacion` (`VERSION_P5 = "v1.10"`). `estado.json` actualizado.

### K réplica 9 (14:34, P5 v1.10, commit `ca90b07`): **cumple** — K vigente para el cableado de la v1.10 `[AUTOR, 2026-12-06]`

- Primera K con el cableado nuevo (§1.1, v1.10): R1 con LOGO y bomba en el circuito 1, R2 en el circuito 2, R3 y R4 en dos circuitos distintos del laboratorio contiguo, todos de 16 A.
- Archivos: `P5v1.10_K_r9_run_18_Test_taken_at_2026-12-06_14-34-38_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_K_r9.txt` (de `output.txt`, commit `6899797` del banco), lecturas DIN en `prueba K replica 9, 06 12 2026.txt`, logs en `logs_servidores_K_r9/`.
- Reposo de 301 s con todo apagado (v1.9). Inicio del tramo a las 14:39:54; termina con «Fin de la corrida K: 690 s». Caudal medio 303.2 L/h; T inlet 20.88 °C; T amb 22.67 °C. Muestreo de 2.17 s (mediana), máximo 3.09 s. Sin recalibrar (calibración del 27-11).

| | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| Sola: transmisor / DIN (A) | 9.79 / 9.56 | 9.27 / 9.27 | 9.48 / 9.42 | 9.12 / 9.02 |
| Sola: diferencia | +2.4 % | 0.0 % | +0.6 % | +1.1 % |
| Las 4: transmisor / DIN (A) | 9.60 / 9.41 | 9.16 / 9.14 | 9.33 / 9.23 | 8.94 / 8.84 |
| Las 4: diferencia | +2.0 % | +0.2 % | +1.1 % | +1.2 % |

- **Criterio cumplido** (8 de 8 dentro del 5 %; máximo 2.4 %).
- Cambio por el recableado (§1.1 pide informarlo):
  - Caída de corriente de cada resistencia al pasar de sola a las 4: −1.2 a −1.9 % (K r6: −6.9 a −8.0 %; K r8: −6.5 a −8.4 %). La caída venía casi toda del cableado compartido.
  - Transmisor sola frente a K r6: R1 +3.6 %, R2 +4.0 %, R3 +1.0 %, R4 0.0 %; tensión DIN de R2 sola 217 V (K r6: 215 V).
  - Transmisor con las 4 frente a K r6: +6.1 a +10.5 %. Potencia con las 4: **6.01 kW** (K r6 5.11 kW, +18 %; K r8 5.23 kW).
  - Por resistencia, la potencia queda en el rango de la identificación (≈ 1.4–1.7 kW); crece la potencia total con las 4 juntas, que en la validación ocurre en tramos de 350 s como máximo (B).
- Tendencia a vigilar: transmisor de R1 frente a DIN +1.4 % (K r6), +2.0 % (K r8), +2.4 % (K r9).
- Canales estables (DE ≤ 0.02 A), sin lecturas en 0 ni en fondo de escala; apagadas y asentadas, 7–9 cuentas. Logs: sin errores en caudal y PWM; válvulas termina con el `TypeError` de apagado ya conocido.

### VB réplica 1, intento 3 (14:55, P5 v1.10, commit `6899797`): **completa, válida** `[AUTOR, 2026-12-06]`

- Archivos: `P5v1.10_VB_r1_run_18_Test_taken_at_2026-12-06_14-55-47_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_VB_r1.txt` (de `output.txt`, commit `f5787bd` del banco), logs en `logs_servidores_VB_r1/`. K vigente: réplica 9 (cableado de la v1.10). Máscara B con `comando_V.csv`; primera del día 1 de validación (B → C).
- Último intento admitido de VB r1 (§7.3). Sin disparos con una resistencia por circuito.
- Reposo de 387 s a 300 L/h, con las 4 resistencias apagadas en todas las muestras (v1.9); pendiente de T4 en los 300 s previos −0.047 °C/min (|·| < 0.05, V2). Inicio del tramo a las 15:02:29; termina a las 16:42:28 con «Fin de la corrida VB: 6000 s», dentro de la ventana de §2.4.
- T0 al inicio 20.99 °C; T amb al inicio 22.58 °C; **T amb media del tramo 22.92 °C** (tras los 900 s, 22.95 °C).
- Validez:
  - Muestreo de 2.24 s (mediana), máximo 2.79 s, sin huecos ni valores faltantes.
  - Consigna de caudal igual a `comando_V.csv` en todas las muestras, admitiendo el desfase de muestreo (≤ 4 s); solo la muestra de t = 0 conserva los 300 L/h del reposo.
  - Máscara B: 3 muestras de estado distintas. En t = 0 rige aún el reposo apagado (escalón declarado en §2.4, v1.9). En t = 2.2 s el comando ya es 100 % en las 4 y el estado de R4 aún no se actualiza, porque las bobinas se están escribiendo. En t = 2152.7 s, el mismo retraso en un cambio de la máscara. El comando no sale del archivo en más de 1 muestra seguida (V1).
  - V3: T amb media 22.92 °C frente a 23.94 °C, la media de IS e IP; diferencia 1.0 °C (± 5 °C).
  - Exclusiones de §3 tras los 900 s: 0 de 2274. Ninguna lectura de Flow1 sobre 420 L/h. **Muestras útiles: 2274.**
  - T1–T4 máx. 36.44 °C. Potencia total máx. 6.20 kW. Sin errores en los servidores de caudal y PWM; el de válvulas termina con el `TypeError` de apagado ya conocido.
- Canales de corriente sin lecturas en 0 ni en fondo de escala. Medias con la resistencia encendida tras los 900 s: R1 9.65 A, R2 9.27 A, R3 9.48 A, R4 9.11 A, coherentes con K r9.
- Interrupciones de VB r1: intento 1 INV común (consumió N); intento 2 INV sin consumir N (desviación 5); intento 3 válido. No se calculó ninguna métrica de validación.

### VC réplica 1 (16:49, P5 v1.10, commit `f5787bd`): **completa, válida** `[AUTOR, 2026-12-06]`

- Archivos: `P5v1.10_VC_r1_run_18_Test_taken_at_2026-12-06_16-49-37_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_VC_r1.txt` (de `output.txt`, commit `6bd22a4` del banco), logs en `logs_servidores_VC_r1/`. K vigente: réplica 9 (cableado sin cambios desde ella). Máscara C con `comando_V.csv`; segunda del día 1 de validación (B → C), lanzada 7 min después del fin de VB r1.
- Reposo de 365 s a 300 L/h, con las 4 resistencias apagadas en todas las muestras (v1.9); pendiente de T4 en los 300 s previos −0.045 °C/min (V2). Inicio del tramo a las 16:55:56; termina a las **18:35:55** con «Fin de la corrida VC: 6000 s».
- T0 al inicio 20.91 °C; T amb al inicio 22.69 °C; **T amb media del tramo 23.19 °C** (tras los 900 s, 23.27 °C).
- Validez:
  - Muestreo de 2.23 s (mediana), máximo 3.34 s, sin huecos ni valores faltantes.
  - Consigna de caudal igual a `comando_V.csv` en todas las muestras, admitiendo el desfase de muestreo (≤ 4 s); solo la muestra de t = 0 conserva los 300 L/h del reposo.
  - Máscara C: 1 muestra distinta, en t = 0 (escalón desde el reposo apagado, declarado en §2.4, v1.9); estado y comando coinciden en todas las demás (V1).
  - V3: T amb media 23.19 °C frente a 23.94 °C, la media de IS e IP; diferencia 0.75 °C (± 5 °C).
  - Exclusiones de §3 tras los 900 s: 0 de 2281. Ninguna lectura de Flow1 sobre 420 L/h. **Muestras útiles: 2281.**
  - T1–T4 máx. 31.28 °C. Potencia total máx. 6.19 kW. Sin errores en los servidores de caudal y PWM; el de válvulas termina con el `TypeError` de apagado ya conocido.
- Canales de corriente sin lecturas en 0 ni en fondo de escala. Medias con la resistencia encendida tras los 900 s: R1 9.69 A, R2 9.30 A, R3 9.51 A, R4 9.10 A, coherentes con K r9 y VB r1. No se calculó ninguna métrica de validación.

### Horario de VC r1 `[AUTOR, 2026-12-06]`

- §2.4: toda corrida del E-set, con su reposo, se desarrolla entre las 07:30 y las 18:00. VC r1 terminó a las 18:35:55, 36 min después del cierre.
- No es una compuerta de validez (V1–V4). **Decisión del autor, tomada antes de lanzarla:** correr VC hoy para mantener el calendario de §2.4 (día 1 B → C) en lugar de pasarla al 07-12, lo que habría exigido una versión nueva de P5. Se registra como desviación del protocolo (§2.4), sin INV, con el precedente del horario de IS (02-12), y se informa en el artículo.

### Cierre del día 1 de validación

- Día 1 (06-12): VB r1 y VC r1 válidas, en orden B → C.
- Siguiente día de campaña (07-12), día 2: K r10, después VC r2 y luego VB r2 (orden C → B). Día 3 (08-12): K, VB r3 y VC r3 (B → C).

## 2026-12-07

Día 2 de validación (orden C → B, §2.4). Cableado de la v1.10 sin cambios desde K r9.

### K réplica 10 (09:31, P5 v1.10, commit `6bd22a4`): **cumple** — K del día `[AUTOR, 2026-12-07]`

- Archivos: `P5v1.10_K_r10_run_18_Test_taken_at_2026-12-07_09-31-31_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_K_r10.txt` (de `output.txt`, commit `4109760` del banco), lecturas DIN en `prueba K replica 10, 07 12 2026.txt` (de `lecturas de los sensores para corrida K replica 10.txt`), logs en `logs_servidores_K_r10/`.
- Reposo de 301 s con todo apagado (v1.9). Inicio del tramo a las 09:36:46; termina con «Fin de la corrida K: 690 s». Caudal medio 299.6 L/h; T inlet 21.16 °C; T amb 22.34 °C. Muestreo de 2.18 s (mediana), máximo 3.60 s. Sin recalibrar (calibración del 27-11).

| | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| Sola: transmisor / DIN (A) | 9.78 / 9.58 | 9.10 / 9.14 | 9.47 / 9.39 | 9.15 / 8.98 |
| Sola: diferencia | +2.1 % | −0.5 % | +0.8 % | +1.8 % |
| Las 4: transmisor / DIN (A) | 9.54 / 9.40 | 9.05 / 9.03 | 9.29 / 9.22 | 8.99 / 8.86 |
| Las 4: diferencia | +1.5 % | +0.2 % | +0.7 % | +1.5 % |

- **Criterio cumplido** (8 de 8 dentro del 5 %; máximo 2.1 %).
- Caída de corriente de cada resistencia al pasar de sola a las 4: −0.5 a −2.4 % (K r9: −1.2 a −1.9 %). Potencia con las 4: **5.96 kW** (K r9: 6.01 kW).
- Transmisor de R1 frente a DIN, sola: +1.4 % (K r6), +2.0 % (K r8), +2.4 % (K r9), +2.1 % (K r10); no sigue subiendo.
- Máscara K: 1 muestra distinta, en t = 481.5 s, al apagar R4: el comando ya estaba en 0 y el estado se actualizó en la muestra siguiente (escritura de las bobinas).
- Canales estables (DE ≤ 0.034 A), sin lecturas en 0 ni en fondo de escala; apagadas y asentadas, 4–6 cuentas. Logs: sin errores en caudal y PWM; válvulas termina con el `TypeError` de apagado ya conocido.
- Habilita VC r2 y luego VB r2.

### VC réplica 2 (09:53, P5 v1.10, commit `4109760`): **completa, válida** `[AUTOR, 2026-12-07]`

- Archivos: `P5v1.10_VC_r2_run_18_Test_taken_at_2026-12-07_09-53-55_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_VC_r2.txt` (de `output.txt`, commit `16e6f13` del banco), logs en `logs_servidores_VC_r2/`. K del día: réplica 10 (cumple). Máscara C con `comando_V.csv`; primera del día 2 (C → B).
- Reposo de 371 s a 300 L/h, con las 4 resistencias apagadas en todas las muestras (v1.9); pendiente de T4 en los 300 s previos −0.045 °C/min (V2). Inicio del tramo a las 10:00:21; termina a las 11:40:19 con «Fin de la corrida VC: 6000 s».
- T0 al inicio 20.67 °C; T amb al inicio 22.58 °C; **T amb media del tramo 23.09 °C** (tras los 900 s, 23.16 °C).
- Validez:
  - Muestreo de 2.23 s (mediana), máximo 4.03 s, sin huecos ni valores faltantes.
  - Consigna de caudal igual a `comando_V.csv` en todas las muestras, admitiendo el desfase de muestreo (≤ 4 s); solo la muestra de t = 0 conserva los 300 L/h del reposo.
  - Máscara C: 4 muestras de estado distintas. En t = 0, el escalón desde el reposo apagado (§2.4, v1.9). En t = 511.7, 1707.7 y 2402.7 s, al encender R4: el comando ya estaba en 100 % y el estado se actualizó en la muestra siguiente (escritura de las bobinas). El comando no sale del archivo en más de 1 muestra seguida (V1).
  - V3: T amb media 23.09 °C frente a 23.94 °C, la media de IS e IP; diferencia 0.85 °C (± 5 °C).
  - Exclusiones de §3 tras los 900 s: 0 de 2268. Ninguna lectura de Flow1 sobre 420 L/h. **Muestras útiles: 2268.**
  - T1–T4 máx. 31.57 °C. Potencia total máx. 5.88 kW. Sin errores en los servidores de caudal y PWM; el de válvulas termina con el `TypeError` de apagado ya conocido.
- Canales de corriente sin lecturas en 0 ni en fondo de escala. Medias con la resistencia encendida tras los 900 s: R1 9.42 A, R2 8.97 A, R3 9.26 A, R4 8.85 A, ≈ 2.7 % bajo VC r1 en las cuatro por igual (tensión de red algo menor); Q_i se mide en cada muestra. No se calculó ninguna métrica de validación.

### VB réplica 2 (11:44, P5 v1.10, commit `16e6f13`): **completa, válida** `[AUTOR, 2026-12-07]`

- Archivos: `P5v1.10_VB_r2_run_18_Test_taken_at_2026-12-07_11-44-05_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_VB_r2.txt` (de `output.txt`, commit `c9a411e` del banco), logs en `logs_servidores_VB_r2/`. K del día: réplica 10 (cumple). Máscara B con `comando_V.csv`; segunda del día 2 (C → B).
- Reposo de 518 s a 300 L/h, con las 4 resistencias apagadas en todas las muestras (v1.9), más largo por venir el banco de VC r2; pendiente de T4 en los 300 s previos −0.049 °C/min (|·| < 0.05, V2). Inicio del tramo a las 11:52:57; termina a las 13:32:57 con «Fin de la corrida VB: 6000 s».
- T0 al inicio 20.91 °C; T amb al inicio 23.36 °C; **T amb media del tramo 23.65 °C** (tras los 900 s, 23.68 °C).
- Validez:
  - Muestreo de 2.24 s (mediana), máximo 4.37 s, sin huecos ni valores faltantes.
  - Consigna de caudal igual a `comando_V.csv` en todas las muestras, admitiendo el desfase de muestreo (≤ 4 s); solo la muestra de t = 0 conserva los 300 L/h del reposo.
  - Máscara B: 2 muestras de estado distintas. En t = 0, el escalón desde el reposo apagado (§2.4, v1.9). En t = 1585.4 s, al encender R4: el comando ya estaba en 100 % y el estado se actualizó en la muestra siguiente. El comando no sale del archivo en más de 1 muestra seguida (V1).
  - V3: T amb media 23.65 °C frente a 23.94 °C, la media de IS e IP; diferencia 0.30 °C (± 5 °C).
  - Exclusiones de §3 tras los 900 s: 0 de 2267. Ninguna lectura de Flow1 sobre 420 L/h. **Muestras útiles: 2267.**
  - T1–T4 máx. 35.78 °C. Potencia total máx. 5.90 kW. Sin errores en los servidores de caudal y PWM; el de válvulas termina con el `TypeError` de apagado ya conocido.
- Canales de corriente sin lecturas en 0 ni en fondo de escala. Medias con la resistencia encendida tras los 900 s: R1 9.42 A, R2 8.99 A, R3 9.27 A, R4 8.90 A, iguales a VC r2. No se calculó ninguna métrica de validación.

### Cierre del día 2 de validación

- Día 2 (07-12): VC r2 y VB r2 válidas, en orden C → B.
- Siguiente día de campaña (08-12), día 3: K r11, después VB r3 y luego VC r3 (orden B → C).

## 2026-12-08

Día 3 de validación (orden B → C, §2.4). Cableado de la v1.10 sin cambios desde K r9.

### K réplica 11 (09:03, P5 v1.10, commit `c9a411e`): **cumple** — K del día `[AUTOR, 2026-12-08]`

- Archivos: `P5v1.10_K_r11_run_18_Test_taken_at_2026-12-08_09-03-51_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_K_r11.txt` (de `output.txt`, commit `bc42c79` del banco), lecturas DIN en `prueba K replica 11, 08 12 2026.txt` (de `lecturas de los sensores para corrida K replica 11.txt`), logs en `logs_servidores_K_r11/`.
- Reposo de 451 s con todo apagado (v1.9). Inicio del tramo a las 09:11:36; termina con «Fin de la corrida K: 690 s». Caudal medio 302.6 L/h; T inlet 20.24 °C; T amb 22.17 °C. Muestreo de 2.19 s (mediana), máximo 3.05 s. Sin recalibrar (calibración del 27-11).

| | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| Sola: transmisor / DIN (A) | 9.95 / 9.75 | 9.29 / 9.25 | 9.60 / 9.55 | 9.31 / 9.10 |
| Sola: diferencia | +2.1 % | +0.4 % | +0.6 % | +2.3 % |
| Las 4: transmisor / DIN (A) | 9.72 / 9.54 | 9.15 / 9.07 | 9.40 / 9.29 | 9.12 / 8.93 |
| Las 4: diferencia | +1.8 % | +0.8 % | +1.2 % | +2.1 % |

- **Criterio cumplido** (8 de 8 dentro del 5 %; máximo 2.3 %).
- Caída de corriente de cada resistencia al pasar de sola a las 4: −1.5 a −2.4 % (K r10: −0.5 a −2.4 %). Potencia con las 4: **6.12 kW** (K r10: 5.96 kW; tensión de red ≈ 1 % mayor).
- Transmisor de R1 frente a DIN, sola: +2.4 % (K r9), +2.1 % (K r10), +2.1 % (K r11); estable.
- Tendencia a vigilar: transmisor de R4 frente a DIN, sola, +1.1 % (K r9), +1.8 % (K r10), +2.3 % (K r11).
- Máscara K: 1 muestra distinta, en t = 540.6 s, al encender las 4: el comando ya estaba en 100 % y el estado de R4 se actualizó en la muestra siguiente (escritura de las bobinas).
- Canales estables (DE ≤ 0.018 A), sin lecturas en 0 ni en fondo de escala; apagadas y asentadas, 4–6 cuentas. Logs: sin errores en caudal y PWM; válvulas termina con el `TypeError` de apagado ya conocido.
- Habilita VB r3 y luego VC r3.

### VB réplica 3 (09:27, P5 v1.10, commit `bc42c79`): **completa, válida** `[AUTOR, 2026-12-08]`

- Archivos: `P5v1.10_VB_r3_run_18_Test_taken_at_2026-12-08_09-27-29_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_VB_r3.txt` (de `output.txt`, commit `702eac1` del banco), logs en `logs_servidores_VB_r3/`. K del día: réplica 11 (cumple). Máscara B con `comando_V.csv`; primera del día 3 (B → C).
- Reposo de 388 s a 300 L/h, con las 4 resistencias apagadas en todas las muestras (v1.9); pendiente de T4 en los 300 s previos −0.044 °C/min (V2). Inicio del tramo a las 09:34:11; termina a las 11:14:11 con «Fin de la corrida VB: 6000 s».
- T0 al inicio 20.28 °C; T amb al inicio 22.48 °C; **T amb media del tramo 23.06 °C** (tras los 900 s, 23.15 °C).
- Validez:
  - Muestreo de 2.20 s (mediana), máximo 2.66 s, sin huecos ni valores faltantes.
  - Consigna de caudal igual a `comando_V.csv` en todas las muestras, admitiendo el desfase de muestreo (≤ 4 s); solo la muestra de t = 0 conserva los 300 L/h del reposo.
  - Máscara B: 1 muestra distinta, en t = 0 (escalón desde el reposo apagado, §2.4, v1.9); estado y comando coinciden en todas las demás (V1).
  - V3: T amb media 23.06 °C frente a 23.94 °C, la media de IS e IP; diferencia 0.88 °C (± 5 °C).
  - Exclusiones de §3 tras los 900 s: 0 de 2308. Ninguna lectura de Flow1 sobre 420 L/h. **Muestras útiles: 2308.**
  - T1–T4 máx. 36.60 °C. Potencia total máx. 6.16 kW. Sin errores en los servidores de caudal y PWM; el de válvulas termina con el `TypeError` de apagado ya conocido.
- Canales de corriente sin lecturas en 0 ni en fondo de escala. Medias con la resistencia encendida tras los 900 s: R1 9.52 A, R2 9.09 A, R3 9.34 A, R4 9.02 A, coherentes con K r11. No se calculó ninguna métrica de validación.
- Con esta corrida se completan las 3 réplicas de la máscara B (n_rep = 3).

### VC réplica 3 (11:17, P5 v1.10, commit `702eac1`): **completa, válida** `[AUTOR, 2026-12-08]`

- Archivos: `P5v1.10_VC_r3_run_18_Test_taken_at_2026-12-08_11-17-59_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_VC_r3.txt` (de `output.txt`, commit `e8d53fa` del banco), logs en `logs_servidores_VC_r3/`. K del día: réplica 11 (cumple). Máscara C con `comando_V.csv`; segunda del día 3 (B → C).
- Reposo de 395 s a 300 L/h, con las 4 resistencias apagadas en todas las muestras (v1.9); pendiente de T4 en los 300 s previos −0.047 °C/min (V2). Inicio del tramo a las 11:24:48; termina a las 13:04:48 con «Fin de la corrida VC: 6000 s».
- T0 al inicio 21.23 °C; T amb al inicio 23.38 °C; **T amb media del tramo 23.68 °C** (tras los 900 s, 23.72 °C).
- Validez:
  - Muestreo de 2.23 s (mediana), máximo 2.72 s, sin huecos ni valores faltantes.
  - Consigna de caudal igual a `comando_V.csv` en todas las muestras, admitiendo el desfase de muestreo (≤ 4 s); solo la muestra de t = 0 conserva los 300 L/h del reposo.
  - Máscara C: 1 muestra distinta, en t = 0 (escalón desde el reposo apagado, §2.4, v1.9); estado y comando coinciden en todas las demás (V1).
  - V3: T amb media 23.68 °C frente a 23.94 °C, la media de IS e IP; diferencia 0.26 °C (± 5 °C).
  - Exclusiones de §3 tras los 900 s: 0 de 2281. Ninguna lectura de Flow1 sobre 420 L/h. **Muestras útiles: 2281.**
  - T1–T4 máx. 30.83 °C. Potencia total máx. 6.00 kW. Sin errores en los servidores de caudal y PWM; el de válvulas termina con el `TypeError` de apagado ya conocido.
- Canales de corriente sin lecturas en 0 ni en fondo de escala. Medias con la resistencia encendida tras los 900 s: R1 9.50 A, R2 9.06 A, R3 9.31 A, R4 8.95 A, coherentes con K r11 y VB r3. No se calculó ninguna métrica de validación.

### Cierre de la validación `[AUTOR, 2026-12-08]`

| Día | Orden | K | B (muestras útiles) | C (muestras útiles) | T amb media B / C (°C) |
|---|---|---|---|---|---|
| 06-12 | B → C | r9 | VB r1 (2274) | VC r1 (2281) | 22.92 / 23.19 |
| 07-12 | C → B | r10 | VB r2 (2267) | VC r2 (2268) | 23.65 / 23.09 |
| 08-12 | B → C | r11 | VB r3 (2308) | VC r3 (2281) | 23.06 / 23.68 |

- 6 de 6 corridas de validación válidas; n_rep = 3 por máscara; 3 días consecutivos con el orden alternado de §2.4. Todas con P5 v1.10 (cableado de una resistencia por circuito) y reposo apagado (v1.9).
- Desviaciones del bloque de validación: desviación 5 (VB r1, intento 2, no consume N; P5 §8) y horario de VC r1 (terminó a las 18:35:55; §2.4). VB r1 intento 1: INV común, consumió N.
- Ninguna métrica de validación calculada hasta este cierre. Siguiente paso: evaluación de C0 y C1 con los modelos congelados (§5.0), cuando el autor lo indique.

## 2026-12-09

### P5 v1.11 congelada `[AUTOR, 2026-12-09]`

- Precisiones de V5 (nueva §4.1), aprobadas antes de calcular cualquier métrica sobre la validación:
  1. Por máscara: R_p (media del RMSE_H a 1000 s del bilineal-PRBS sobre las 3 réplicas) frente a R_pers (ídem de la persistencia, T̂4(t + H) = T4(t)), en los mismos t de §5.1; cumple si R_p < R_pers.
  2. FIT_H,j = 1 − RMSE_H,j / s_j por réplica (s_j: desviación estándar, n − 1, de la T4 medida en t + H), promediado por máscara; cumple si ≥ 50 %.
  3. Si falla en al menos una máscara, INV de toda la identificación: se repiten IS e IP (cableado v1.10, declarado), se reestiman los modelos con el código congelado y se reevalúan VB y VC sin repetirlas; consume N de IS e IP.
- Sin cambios de umbrales, modelos, matriz ni datos. Código de campaña sin cambios (`VERSION_P5 = "v1.10"`, commit `ca90b07`); pasa a `"v1.11"` solo si hay que repetir IS e IP.
- v1.10 archivada en `P5_Diseno_v1.10.md` (SHA-256 `b3768263…e8c3d0`). v1.11: SHA-256 `b47e54d92be1c7f751feb0f299cd5ce001ec7456a9ccebbef0044b27cbfb8f0f`. `estado.json` actualizado.
- Siguiente paso: evaluación de V5 por máscara; si cumple en B y C, C0 y C1.

### Script de V5 fijado antes de leer la validación `[AUTOR, 2026-12-09]`

- `campana/evaluar_v5.py`, SHA-256 `09e6d222ca072c9501c600dfd483d171d4cf738e36b65812662932080d2c5b05`. Importa sin cambios el preprocesamiento y la simulación de `estimar_modelos.py` (SHA-256 `7e2e8dad…51c2a6`) y los parámetros de `campana/modelos/estimacion.json` (`d0299c04…3612b`).
- Detalles de implementación aprobados por el autor (E1–E5, cabecera del script): H = 455 pasos = 1001.0 s; primer t = 899.8 s y último con t + H = 5999.4 s; un t entra si t y t + H son válidos; persistencia y s_j con la T4 corregida de la grilla; retardo d como en la estimación.
- Verificación: reproduce exactamente el RMSE de T4 de simulación libre congelado (IP, bilineal-PRBS: 0.654489 °C; IS, bilineal-suave: 0.723398 °C).
- Prueba con datos de identificación (`campana/resultados/v5_prueba_identificacion.json`), solo como prueba del código:

| | n de t | RMSE_H bilineal-PRBS | RMSE_H persistencia | s de T4 | FIT_H |
|---|---|---|---|---|---|
| IP (ajuste) | 1864 | 0.648 °C | 3.879 °C | 2.819 °C | 77.0 % |
| IS (no usada por este modelo; misma máscara A) | 1864 | 0.885 °C | 3.915 °C | 2.955 °C | 70.1 % |

- Hasta este commit no se leyó ningún archivo de VB ni VC con el script. La evaluación de V5 sobre la validación se corre una sola vez, con este script.

### V5 sobre la validación: **cumple en B y en C** `[AUTOR, 2026-12-09]`

- Corrida única de `campana/evaluar_v5.py` (SHA-256 `09e6d222…5c2b05`, commit `0e5c932`) sobre VB r1–r3 y VC r1–r3. Resultado en `campana/resultados/v5.json` (SHA-256 `2dbe6c83c2aeb7df44e75317c42fd935ca3feb666eead446d1d65e03b41110fb`); los SHA-256 de los 6 CSV coinciden con los de `crudos/`. H = 455 pasos = 1001.0 s; 1864 instantes t por corrida.

| Corrida | RMSE_H bilineal-PRBS | RMSE_H persistencia | s de T4 | FIT_H | Error medio |
|---|---|---|---|---|---|
| VB r1 | 0.508 °C | 5.244 °C | 3.731 °C | 86.4 % | +0.00 °C |
| VB r2 | 0.584 °C | 4.915 °C | 3.587 °C | 83.7 % | −0.00 °C |
| VB r3 | 0.657 °C | 5.170 °C | 3.709 °C | 82.3 % | +0.17 °C |
| VC r1 | 0.568 °C | 3.465 °C | 2.136 °C | 73.4 % | +0.25 °C |
| VC r2 | 0.529 °C | 3.276 °C | 1.980 °C | 73.3 % | −0.15 °C |
| VC r3 | 0.625 °C | 3.327 °C | 2.035 °C | 69.3 % | +0.39 °C |

| Máscara | R_p | R_pers | R_p < R_pers | FIT_H | ≥ 50 % | V5 |
|---|---|---|---|---|---|---|
| B | 0.583 °C | 5.109 °C | sí | 84.1 % | sí | cumple |
| C | 0.574 °C | 3.356 °C | sí | 72.0 % | sí | cumple |

- Identificación válida: el bilineal-PRBS sirve como referencia de C0. No hacen falta corridas nuevas en el banco; **la adquisición de la campaña queda cerrada** y el cableado provisorio de la v1.10 puede desarmarse.
- Diagnóstico (§4.1, sin compuerta): el RMSE_H en validación (≈ 0.58 °C) es del orden del de IP (0.648 °C) y menor que el de IS (0.885 °C), con error medio pequeño; sin indicios de sobreajuste. El FIT_H menor en C se debe a la menor variación de T4 con esa máscara (s ≈ 2.0 frente a ≈ 3.7 °C), no a un error mayor.
- Siguiente paso: C0 y C1 (§5.1–§5.4).

### Script de C0 y C1 fijado antes de leer la validación `[AUTOR, 2026-12-09]`

- `campana/evaluar_c0_c1.py`, SHA-256 `69b82e90b9ca8348675857b089bd5477cae881ca2eec0209aeca0a521c9a306f`. Importa sin cambios `estimar_modelos.py` (preprocesamiento, simulación y modelos congelados) y `evaluar_v5.py` (ventana, H y exclusiones, E1–E5).
- Detalles de implementación aprobados por el autor (F1–F5, cabecera del script): mismos t que V5 para los tres modelos y la persistencia; u_B por máscara con las medias de las réplicas (ē y RMSE_H); FOPDT en la validación con las entradas del reposo (300 L/h, Q = 0) antes de t = 0 (v1.9); desigualdades tal como en §5.3 y §5.4; persistencia y E7 (C4) informados sin regla.
- Verificación: reproduce exactamente el RMSE de simulación libre del FOPDT-PRBS sobre IP (0.804151 °C); con la entrada de t = 0, la simulación del FOPDT coincide con la del script congelado (diferencia 0); reglas de §5.3 y §5.4 y combinación B/C probadas con casos sintéticos.
- Prueba con datos de identificación (`campana/resultados/c0_c1_prueba_identificacion.json`), solo como prueba del código (cada bilineal se ajustó con una de ellas):

| | Bilineal-suave | Bilineal-PRBS | FOPDT-PRBS | Persistencia |
|---|---|---|---|---|
| IS | 0.664 °C | 0.885 °C | 1.414 °C | 3.915 °C |
| IP | 0.929 °C | 0.648 °C | 1.075 °C | 3.879 °C |

- Hasta este commit no se leyó ningún archivo de VB ni VC con este script. La evaluación de C0 y C1 se corre una sola vez, con este script.

### C0 y C1 sobre la validación: **C0 = PAR (sostenido en C)**, **C1 = sostenido** `[AUTOR, 2026-12-09]`

- Corrida única de `campana/evaluar_c0_c1.py` (SHA-256 `69b82e90…a9306f`, commit `4b016e0`) sobre VB r1–r3 y VC r1–r3. Resultado en `campana/resultados/c0_c1.json` (SHA-256 `5ad3883d93815bc7e92eb4e0f7bb20be9bbd98dc7aa3f341af7839519d114504`). H = 1001 s; 1864 instantes t por corrida.

| Corrida | Bilineal-suave | Bilineal-PRBS | FOPDT-PRBS | Persistencia |
|---|---|---|---|---|
| VB r1 | 1.037 | 0.508 | 1.179 | 5.244 |
| VB r2 | 1.070 | 0.584 | 1.148 | 4.915 |
| VB r3 | 1.076 | 0.657 | 1.127 | 5.170 |
| VC r1 | 0.856 | 0.568 | 1.292 | 3.465 |
| VC r2 | 1.003 | 0.529 | 1.260 | 3.276 |
| VC r3 | 0.754 | 0.625 | 1.261 | 3.327 |

RMSE_H en °C.

**C0 (§5.3)**

| | B | C |
|---|---|---|
| R_s / R_p | 1.061 / 0.583 °C | 0.871 / 0.574 °C |
| m (M = R_p + 0.5) | 0.500 °C | 0.500 °C |
| d̄ | 0.478 °C | 0.297 °C |
| σ_d (≤ m/2 = 0.25) | 0.056 | 0.173 |
| u_comb (u_A, u_B) | 0.064 (0.032, 0.055) | 0.119 (0.100, 0.065) |
| d̄ + u_comb / d̄ − u_comb | 0.542 / 0.414 | 0.416 / 0.178 |
| Desenlace | no concluyente (orden 4, banda intermedia) | sostenido (orden 2) |

- Combinación (§5.3): **C0 = PAR, acotado a la máscara C**. B y C son los subconjuntos declarados a priori (R8 de P6). Destino por la metodología: retorno directo a P2.

**C1 (§5.4)**

| | B | C |
|---|---|---|
| R_bil-PRBS / R_FOPDT | 0.583 / 1.152 °C | 0.574 / 1.271 °C |
| d̄₁ ± u_comb | −0.569 ± 0.059 °C | −0.697 ± 0.036 °C |
| Desenlace | sostenido | sostenido |

- **C1 = sostenido.**

**Observaciones (sin efecto en los desenlaces)**
- B quedó a 0.022 °C del margen (d̄ = 0.478 °C frente a m = 0.5 °C); la incertidumbre no permite situarlo a ningún lado.
- El bilineal-suave subestima T4 en forma sistemática: error medio −0.57 °C (B) y −0.40 °C (C), frente a +0.06 y +0.16 °C del PRBS; coherente con sus g_i menores (g1 0.55 frente a 0.68). Diagnóstico, no desenlace.
- E7 / C4 (exploratorio): la secuencia PI de la validación no tiene instantes con caudal medio en 200–267 L/h (tramo vacío en las 6 corridas); C4 no es evaluable con estos datos.

### Retorno PAR a P2 por C0: C-set v1.8 y J2.5 `[AUTOR, 2026-12-09]`

- `P2_Claims.md` (C-set v1.8): C0 acotado a la máscara de validación C, estado **parcial (PAR)**; nuevo **L3 medido** (máscara B: d̄ = 0.478 ± 0.064 °C frente a m = 0.5 °C, banda intermedia); alcance del PAR declarado (B y C son dos realizaciones del mismo procedimiento; las diferencias de diseño entre máscaras se describen y las explicaciones del resultado de B quedan como hipótesis posteriores, para la discusión); C1 sostenido; C4 no evaluable con la validación (sin instantes en 200–267 L/h).
- `P3_Jerarquia.md` (J2.5): cambio de la condición de validez de C0 registrado; nodo L3 en el grafo; grafo sin reejecutar (PAR sobre C0); L2 corregido a 2 máscaras (desactualizado desde C-set v1.5).
- P4 y P5 sin cambios: no se pide evidencia nueva. Siguiente fase: P7.

### C3 (exploratorio): **sostenido** `[AUTOR, 2026-12-09]`

- `campana/evaluar_c3.py` (SHA-256 `627c90ad43ec66a6d7156a47272e294760971b851887b71cbac07fd24bd36d45`) sobre los intervalos bootstrap de `campana/modelos/estimacion.json` (SHA-256 verificado `d0299c04…3612b`, congelado el 2026-12-03). Resultado en `campana/resultados/c3.json` (SHA-256 `ce88a7eb147ac5a18826106bebdbf5cccd68a5197b18fffb266d1ec2bc7e4f2b`). No usa datos de validación.

| Parámetro | Bilineal-suave (IC 95 %) | Bilineal-PRBS (IC 95 %) | Solapan |
|---|---|---|---|
| C1 (kJ/K) | 13.61 [8.68, 18.50] | 11.98 [10.88, 14.25] | sí |
| C2 (kJ/K) | 7.02 [5.56, 13.19] | 7.79 [6.85, 12.42] | sí |
| C3 (kJ/K) | 11.83 [9.42, 13.12] | 11.83 [10.51, 12.61] | sí |
| C4 (kJ/K) | 9.48 [8.25, 12.01] | 9.96 [8.27, 11.90] | sí |

- Regla de §5.4: sostenido si los intervalos se solapan; se solapan los cuatro, así que el resultado no depende de si se exige uno o todos.
- Observaciones (sin efecto en el desenlace): intervalos de la rama suave más anchos (C1: 9.8 frente a 3.4 kJ/K), coherente con menos información sobre el término ṁ·cp con caudal suave; fuera de C3, los g1 apenas se tocan (suave 0.40–0.59, PRBS 0.59–0.70), en línea con el sesgo negativo del bilineal-suave en la validación. Con la tabla «interpreta» de P3: en la máscara C, C0 y C3 se cumplen («la rama suave identificó la misma física»).

### P7: F-set v1 congelado `[AUTOR, 2026-12-09]`

- `P7_Estructura_figuras.md` (SHA-256 `ee35d72f07c4635806d35510deb61c8b204cb70457c4f4c2eb2d74528b4c60cd`): esqueleto argumental, matriz de anclas (C0 en F4b), F1–F5 (`figuras/`, `campana/figuras_p7.py`), T1–T3 en el manuscrito único `manuscrito/manuscrito.tex` (T3 con `campana/tablas_p7.py`), suplementario y verificación R1–R12, sin FSD.
- Figuras contrastadas con la bitácora y los JSON de P6. Pendiente fuera de P7: formato del suplementario y de los datos, al elegir revista. Siguiente: P8 (redacción).

### Tabla S1 calculada desde los crudos; dos diferencias con las tablas de K de la bitácora `[2026-12-09]`

- Las lecturas DIN de K r3–r11 se pasaron a `datos_campana/k_lecturas_din.csv` con `campana/transcribir_din_k.py` (8 lecturas por archivo, con el SHA-256 del `.txt` de origen); los amperios coinciden con los de las tablas de K de esta bitácora. La Tabla S1 del manuscrito se calcula ahora desde los CSV crudos de K (media desde los 25 s de cada etapa, hasta el fin de la etapa según la máscara de K) y ese CSV, sin leer la bitácora.
- Diferencias con las tablas de K registradas, sin efecto en ninguna clasificación (todas siguen dentro del 5 %):
  - K r7, R4 con las 4: −1.7 % (la bitácora, −1.8 %, dividió valores ya redondeados: 7.70/7.84).
  - K r8, R4 sola: +0.5 % (la bitácora, +0.1 %, incluyó la muestra de t = 480.4 s, con la etapa ya terminada y la corriente bajando; la entrada de K r8 ya anotaba 9.16 A y +0.4 % sin esa muestra).
- Los valores de la Tabla S1 son los calculados desde los crudos.

### Retorno RED de P8 a P7: serie temporal al cuerpo (F-set v1.2) `[AUTOR, 2026-12-09]`

- La figura de series de predicción (antes S-F1, suplementario) pasa al cuerpo como F6 (`figuras/F6_series`), en Resultados §3.4 después de F4, como ancla secundaria de C0, C1 y E4. Motivo: el contraste entre la T4 medida y las predicciones es un resultado relevante para el lector. Las anclas principales y los datos de P6 no cambian; la réplica sigue elegida por la regla fija (d_j más cercano a d̄). En Resultados se describe solo con hechos; la explicación del sesgo del modelo suave sigue como hipótesis (I4) en la Discusión.

### Esquema del banco en Métodos (F-set v1.3) y sin cita al artículo anterior `[AUTOR, 2026-12-09]`

- El artículo anterior del autor (banco de receptores) no está publicado: se quitó su cita del manuscrito y de `references.bib`. La descripción del banco queda parafraseada, sin cita.
- Nuevo esquema TikZ del banco como Fig. 1 (Métodos §2.1), dentro del manuscrito único: misma idea del circuito del artículo anterior, con otro estilo, y la capa de medición de este estudio (T0–T4, caudal, s_i por SSR, I_i, Q_i = s_i R_i I_i², Raspberry Pi, LOGO!8, PC). Retorno RED de P8 a P7 registrado (F-set v1.3); las demás figuras se corren un número.

### Etiquetas para el lector, tabla de claims y diagrama de la metodología (F-set v1.4) `[AUTOR, 2026-12-09]`

- En el manuscrito los claims pasan a H1 (C0), A1 (C1), A2 (C2), A3 (C7), E1 (C3) y E2 (C4), definidos en una tabla de claims (Tabla 1). Se usó H1 y no H porque H es el horizonte de predicción. Los límites y la premisa S5 quedan con títulos descriptivos; las corridas con nombres descriptivos, y sus códigos solo en la Tabla 2 y la Tabla S5, definidos en el pie.
- Diagrama de flujo de la metodología (TikZ, una columna, con fechas) como Fig. 1 al inicio de Métodos, en el estilo del diagrama del artículo anterior del autor. Retorno RED de P8 a P7 registrado (F-set v1.4). La trazabilidad conserva los C# internos con la tabla de equivalencias.

### Comentarios del autor al borrador (2026-12-09): A y B aplicados `[AUTOR, 2026-12-09]`

- Texto: MPC, cita y aclaración en la Introducción; unidades como «L/h per second»; sin referencias entre paréntesis; inglés de EE. UU.; Δt en vez de T_s; ecuación del bilineal con ρ c_p V̇ (caudal volumétrico medido); explicaciones de simulación libre, óptimo, bootstrap, permanencias, compuertas, reintento, confirmatorio y exploratorio, u_B, no inferioridad, margen de 0.5 °C, FIT de 50 % y umbral de 1.5; log de robustez antes que paridad; sin subtítulo «Interpretation». Origen de las tolerancias de paridad: redactado desde P5 §2.4, pendiente de confirmación del autor.
- Figuras: legibles en escala de grises; señales en paneles separados y máscaras por colector; F4 vertical; desenlace en el eje y de los paneles de diferencias; diagrama numerado con el propósito de cada paso; cajas del esquema del banco separadas (F-set v1.4b, solo presentación).
- Pendiente (C, aprobado): reescritura de la novedad e introducción de H1–E2 en la Introducción, parámetros de los modelos en el cuerpo, fusión de §3.1 y §3.2, sección de preregistro y desviaciones con la declaración de IA al final, y revisión del término «error index».
- Riesgo declarado por el autor: el banco debe desarmarse en menos de un mes, antes de la publicación; un pedido de más corridas por parte de un revisor no podría cumplirse con el mismo banco.

## 2026-12-10

### P5-X congelada: extensión con 8 máscaras nuevas `[AUTOR, 2026-12-10]`

- `P5_Extension_Diseno.md` v1 y, el mismo día, **v1.1**: la octava máscara pasa de K a **L** porque `mascara_K.csv` es la del chequeo diario de corriente (el script de generación se negó a sobrescribirla; ese archivo quedó intacto). Sin datos adquiridos. Hash y versión en `estado.json` (`P5X_congelada`).
- Regla principal H1x (límite unilateral al 95 % de la media de e_k = d_k − m_k), V5x, A1x, E3x y E4x confirmados por el autor. Inicio el 14-12-2026, ventana hasta el 27-12-2026, desarme del banco desde el 11-01-2027.

### Máscaras D–J y L generadas y orden sorteado

- `campana/generar_mascaras_extension.py` (SHA-256 `309d637f6a6525037b89f3622bbd57a7a6a5eaa9ccba39c466caf1afeaab399d`) reutiliza sin cambios el procedimiento de `generar_senales.py`; antes de generar comprobó que reproduce `mascara_B.csv` y `mascara_C.csv` byte a byte.
- Manifiesto: `campana/senales/manifiesto_extension.json` (SHA-256 `c9fe0004f090cae92d8a9b82a814785c8a549de2461ad3179ff8347b8e5c21aa`), con los hashes de los 8 CSV, la verificación de cada máscara (8 a 12 transiciones por colector en 6000 s) y sus propiedades.
- Fracción del tiempo con las cuatro resistencias encendidas: D 5.2 %, E 4.9 %, F 8.0 %, G 4.8 %, H 2.3 %, I 8.4 %, J 0.0 %, L 2.5 % (A 4.1 %, B 12.7 %, C 2.0 %). Ninguna máscara nueva llega a la fracción de B, así que E3x explora un rango de 0 a 8.4 %.
- **Orden de las corridas** (semilla 20261134): día 1 VG, VD, VF; día 2 VL, VJ, VI; día 3 VE, VH.

### Código de la extensión listo antes de la campaña

- **Banco** (`banco-control-identificacion`, commit `dc4edd4`, rama `campana-identificacion-p5`): corridas VD–VJ y VL en `campana_p5.py` con `comando_V.csv` y su máscara; las 8 máscaras y `manifiesto_extension.json` copiados a `senales_p5/`, y el script comprueba sus hashes antes de partir; `VERSION_P5 = "Xv1.1"` (archivos `P5Xv1.1_…`); `main_control_rec.py` preparado para K r12. Probado sin hardware: las 10 corridas de validación cargan con su máscara y su hash. **Pendiente: push del autor y traer los archivos al PC del laboratorio.**
- **Análisis**: `campana/evaluar_extension.py` (SHA-256 `05bf88c379cc57d3dfd1c370523435e5edc0774dbd8eac364ed92a09db3da1e8`), que importa sin cambios `estimar_modelos.py`, `evaluar_v5.py` y `evaluar_c0_c1.py`. Probado solo con las 6 corridas de validación del Estudio 1, cada una tratada como una máscara (`campana/resultados/extension_prueba.json`): reproduce sus d_j, d1_j y FIT_H. Reglas de H1x y A1x probadas con casos límite. No se ha leído ninguna corrida de la extensión. La lista de corridas válidas por máscara (`datos_campana/extension_corridas_validas.json`) se escribe tras la clasificación de validez de cada corrida.

## 2026-12-14

Día 1 de la extensión (P5-X v1.1, orden VG → VD → VF). Cableado de la v1.10 sin cambios.

### K réplica 12 (08:17, P5-X v1.1, commit `dc4edd4`): **cumple** — K del día `[AUTOR, 2026-12-14]`

- Archivos: `P5Xv1.1_K_r12_run_18_Test_taken_at_2026-12-14_08-17-04_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_K_r12.txt` (de `output.txt`, commit `b579d2f` del banco), lecturas DIN en `prueba K replica 12, 14 12 2026.txt` (de `lecturas de sensores corrida K, réplica 12.txt`, grabadas y transcritas), logs en `logs_servidores_K_r12/`.
- Reposo de 420 s con todo apagado. Tramo de 690 s («Fin de la corrida K: 690 s»), 332 muestras. Caudal medio 286.6 L/h; T inlet 19.37 °C; T amb 21.78 °C. Muestreo de 2.06 s (mediana), máximo 4.0 s, sin huecos. Sin recalibrar (calibración del 27-11).

| | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| Sola: transmisor / DIN (A) | 9.48 / 9.40 | 8.93 / 8.95 | 9.16 / 9.16 | 9.05 / 8.94 |
| Sola: diferencia | +0.9 % | −0.2 % | 0.0 % | +1.2 % |
| Las 4: transmisor / DIN (A) | 9.32 / 9.20 | 8.94 / 8.95 | 9.05 / 9.03 | 8.93 / 8.78 |
| Las 4: diferencia | +1.3 % | −0.1 % | +0.2 % | +1.8 % |

- **Criterio cumplido** (8 de 8 dentro del 5 %; máximo 1.8 %). Calculado con `corriente_transmisor()` de `campana/tablas_p7.py`, igual que K r3–r11; lecturas DIN en `k_lecturas_din.csv` (`transcribir_din_k.py`, ahora r3–r12).
- **Tensión de red más baja:** DIN 210–219 V con cada resistencia sola (K r11: 217–223 V). Corriente 3–4 % menor y potencia con las 4 de **5.75 kW** (K r11: 6.12 kW). La razón corriente/tensión de cada resistencia es la de K r11 (R3 −1.8 %, del orden de la resolución de lectura): las perillas no se movieron.
- **Caudal más bajo con la misma apertura de válvula:** 287 L/h con comando de 300 L/h y registro de la válvula 207 (K r10 y K r11: 300–303 L/h con 209). Explicación probable, no demostrada: la bomba entrega menos con la tensión más baja. No es una compuerta (los modelos usan el caudal medido); se vigila el caudal con comando de 400 L/h en VG frente a los ≈ 375 L/h de VB y VC.
- Máscara K: 1 muestra distinta, en t = 481.5 s (R4 aún marcada encendida una muestra después de apagarse; mismo retraso de escritura que en K r11). T1–T4 máx. 28.0 °C. Canales sin lecturas en 0 ni en fondo de escala. Logs: sin errores en caudal y PWM; válvulas termina con el `TypeError` de apagado ya conocido.
- Habilita VG, VD y VF.

### VG réplica 1 (09:49, P5-X v1.1, commit `b579d2f`): **completa, válida** `[AUTOR, 2026-12-14]`

- Archivos: `P5Xv1.1_VG_r1_run_18_Test_taken_at_2026-12-14_09-49-21_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_VG_r1.txt` (de `output.txt`, commit `bb51c18` del banco), logs en `logs_servidores_VG_r1/`. K del día: réplica 12 (cumple). Máscara G con `comando_V.csv`; primera del día 1 de la extensión. SHA-256 de `comando_V.csv` y `mascara_G.csv` del banco iguales a los de `campana/senales/`.
- Reposo de 431 s a 300 L/h, con las 4 resistencias apagadas en todas las muestras; pendiente de T4 en los 300 s previos **+0.048 °C/min** (V2, límite 0.05; la más cercana al límite hasta ahora, VB r3 y VC r3: −0.044 y −0.047). Inicio del tramo a las 09:56:47; termina a las 11:36:45 con «Fin de la corrida VG: 6000 s».
- T0 al inicio 19.80 °C; T amb al inicio 21.84 °C; **T amb media del tramo 22.29 °C** (tras los 900 s, 22.34 °C; rango 21.78–22.57 °C).
- Validez:
  - Muestreo de 2.10 s (mediana), sin valores faltantes. Un hueco de 5.72 s en t = 4371 s (11:09:38), precedido de uno de 3.5 s: ≈ 2 muestras perdidas de 2846 (≈ 0.1 %, V1 ≤ 2 %).
  - Consigna de caudal igual a `comando_V.csv` en todas las muestras, admitiendo el desfase de muestreo (≤ 4 s); solo la muestra de t = 0 conserva los 300 L/h del reposo.
  - Máscara G: 2 muestras distintas, en t = 0 (escalón desde el reposo apagado) y en t = 3314.9 s (R4 aún marcada encendida 1.9 s después de su apagado programado en t = 3313 s; retraso de muestreo, como en K r11 y K r12). Estado y comando coinciden en todas las demás (V1).
  - V3: T amb media 22.29 °C frente a 23.94 °C, la media de IS e IP; diferencia 1.66 °C (± 5 °C).
  - Exclusiones de §3 tras los 900 s: 0 de 2409. Ninguna lectura de Flow1 sobre 420 L/h. **Muestras útiles: 2409.**
  - T1–T4 máx. 33.41 °C. Potencia total máx. 5.89 kW. Sin errores en los servidores de caudal y PWM; el de válvulas termina con el `TypeError` de apagado ya conocido.
- **Caudal con comando de 400 L/h: 375.9 L/h** (Flow1, tras los 900 s), igual que los ≈ 375 L/h de VB y VC: la tensión más baja del día no redujo el rango de caudal. Con comando de 200 L/h: 211.9 L/h.
- Canales de corriente sin lecturas en 0 ni en fondo de escala. Medias con la resistencia encendida tras los 900 s: R1 9.19 A, R2 8.91 A, R3 9.05 A, R4 8.77 A, 1–2 % bajo VB r3, coherente con la tensión de K r12. Las lecturas bajo 8 A con la resistencia encendida son la subida del transmisor (≈ 8 s) tras cada encendido, igual que en VB r3.
- Fracción del tramo útil con las cuatro encendidas: 5.8 %. No se calculó ninguna métrica de predicción; `evaluar_extension.py` se corre una sola vez al final.
- Registrada en `datos_campana/extension_corridas_validas.json` (G). Habilita VD.

### VD réplica 1, intento 1 (11:48, P5-X v1.1, commit `bb51c18`): **INV; no consume N (desviación 6)** `[AUTOR, 2026-12-14]`

- Archivos: `P5Xv1.1_VD_r1_run_18_Test_taken_at_2026-12-14_11-48-13_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_VD_r1_intento1.txt` (de `output.txt`, commit `448eb67` del banco), logs en `logs_servidores_VD_r1_intento1/`. K del día: réplica 12. Máscara D con `comando_V.csv`; segunda del día 1.
- Inicio del tramo a las 11:54:28 (t = 375.0 s). Última muestra a las 12:22:18, en t = 1670 s del tramo (808 muestras). Muestreo hasta ahí de 2.07 s (mediana), máximo 2.67 s; T1–T4 máx. 29.3 °C.
- Causa: `main_control_rec.py` se detuvo con «ERROR EN EL LAZO»: `ModbusIOException` al leer T inlet en el LOGO 192.168.0.250 (`inlet_temperature()`, línea 116, sin manejo de errores). Apagó resistencias y bomba; la salida no tiene la línea «Client stopped by user». El servidor de caudal registró un error Modbus a las 12:22:25 y se reconectó.
- En el instante de la falla estaban encendidas R2 y R4 (circuitos distintos, cableado v1.10), con 9.07 y 9.00 A estables hasta la última muestra; en los 15 min previos, 2.1 resistencias encendidas en promedio.
- **El banco no perdió la alimentación** (relato del autor; causa probable: falla de comunicación con el LOGO, sin explicación conocida). No se cumple la condición 1 de §7.1: por la regla escrita era INV común. **Decisión del autor: no consume N** (desviación 6, P5-X v1.2 §8.1). Datos no analizados: no se calculó ninguna métrica ni estimación.
- Corrección antes del intento 2: reintento acotado de las lecturas Modbus del lazo (T inlet, corrientes, estados de bomba, resistencias y solenoide; hasta 3 reintentos con reconexión, sin iniciar uno pasados 10 s), commit `c6b0af0` del banco, probado sin hardware con un cliente simulado. `VERSION_P5 = "Xv1.2"`: los archivos del intento 2 se llamarán `P5Xv1.2_VD_r1_…`. **Pendiente: push del autor y traer el commit al PC del laboratorio antes del intento 2.**
- P5-X v1.2 congelada el 2026-12-14 (SHA-256 `246dd8dc…d7d5ea2`); v1.1 archivada en `P5_Extension_Diseno_v1.1.md`.

### VD réplica 1, intento 2 (12:49, P5-X v1.2, commit `c6b0af0`): **completa, válida** `[AUTOR, 2026-12-14]`

- Archivos: `P5Xv1.2_VD_r1_run_18_Test_taken_at_2026-12-14_12-49-46_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_VD_r1.txt` (de `output.txt`, commit `999148a` del banco), logs en `logs_servidores_VD_r1/`. K del día: réplica 12 (cumple). Máscara D con `comando_V.csv`; segunda del día 1. SHA-256 de `mascara_D.csv` del banco igual al de `campana/senales/`.
- Primera corrida con el reintento de las lecturas Modbus (P5-X v1.2): **ningún aviso Modbus** en la terminal; el reintento no actuó.
- Reposo de 339 s a 300 L/h, con las 4 resistencias apagadas en todas las muestras; pendiente de T4 en los 300 s previos −0.046 °C/min (V2). Inicio del tramo a las 12:55:40; termina a las 14:35:40 con «Fin de la corrida VD: 6000 s» y «Client stopped by user».
- T0 al inicio 18.68 °C; T amb al inicio 22.69 °C; **T amb media del tramo 22.77 °C** (tras los 900 s, 22.78 °C; rango 22.52–22.97 °C).
- Validez:
  - Muestreo de 2.16 s (mediana), máximo 2.80 s, sin huecos ni valores faltantes.
  - Consigna de caudal igual a `comando_V.csv` en todas las muestras, admitiendo el desfase de muestreo (≤ 4 s); solo la muestra de t = 0 conserva los 300 L/h del reposo.
  - Máscara D: 4 muestras distintas, en t = 0 (escalón desde el reposo apagado) y en t = 1188.2, 4585.3 y 5627.1 s, entre 0.15 y 2.25 s después de una transición programada (retraso de muestreo). Estado y comando coinciden en todas las demás (V1).
  - V3: T amb media 22.77 °C frente a 23.94 °C, la media de IS e IP; diferencia 1.17 °C (± 5 °C).
  - Exclusiones de §3 tras los 900 s: 0 de 2343. Ninguna lectura de Flow1 sobre 420 L/h. **Muestras útiles: 2343.**
  - T1–T4 máx. 32.91 °C. Potencia total máx. 5.86 kW. Sin errores en los servidores de caudal y PWM; el de válvulas termina con el `TypeError` de apagado ya conocido.
- Caudal con comando de 400 L/h: 375.6 L/h; con 200 L/h: 211.3 L/h (como VG).
- Canales de corriente sin lecturas en 0 ni en fondo de escala. Medias con la resistencia encendida tras los 900 s: R1 9.24 A, R2 8.92 A, R3 9.07 A, R4 8.84 A, coherentes con VG y K r12. Lecturas bajo 8 A: subida del transmisor tras cada encendido.
- Fracción del tramo útil con las cuatro encendidas: 6.1 %. No se calculó ninguna métrica de predicción.
- Registrada en `datos_campana/extension_corridas_validas.json` (D). VD réplica 1 cerrada: intento 1 INV sin consumir N (desviación 6), intento 2 válido. Habilita VF.

### VF réplica 1 (15:38, P5-X v1.2, commit `999148a`): **completa, válida** `[AUTOR, 2026-12-14]`

- Archivos: `P5Xv1.2_VF_r1_run_18_Test_taken_at_2026-12-14_15-38-37_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_VF_r1.txt` (de `output.txt`, commit `a8c76b3` del banco), logs en `logs_servidores_VF_r1/`. K del día: réplica 12 (cumple). Máscara F con `comando_V.csv`; tercera del día 1. SHA-256 de `mascara_F.csv` del banco igual al de `campana/senales/`. Ningún aviso Modbus.
- Reposo de 302 s a 300 L/h, con las 4 resistencias apagadas en todas las muestras; pendiente de T4 en los 300 s previos −0.017 °C/min (V2). Inicio del tramo a las 15:43:53; termina a las 17:23:52 con «Fin de la corrida VF: 6000 s» y «Client stopped by user».
- T0 al inicio 18.60 °C; T amb al inicio 22.72 °C; **T amb media del tramo 23.09 °C** (tras los 900 s, 23.15 °C; rango 22.61–23.45 °C).
- Validez:
  - Muestreo de 2.18 s (mediana), máximo 2.51 s, sin huecos ni valores faltantes.
  - Consigna de caudal igual a `comando_V.csv` en todas las muestras, admitiendo el desfase de muestreo (≤ 4 s); solo la muestra de t = 0 conserva los 300 L/h del reposo.
  - Máscara F: 3 muestras distintas, en t = 0 (escalón desde el reposo apagado) y en t = 712.9 y 5106.6 s, 0.9 y 1.6 s después de una transición programada (retraso de muestreo). Estado y comando coinciden en todas las demás (V1).
  - V3: T amb media 23.09 °C frente a 23.94 °C, la media de IS e IP; diferencia 0.85 °C (± 5 °C).
  - Exclusiones de §3 tras los 900 s: 0 de 2346. Ninguna lectura de Flow1 sobre 420 L/h. **Muestras útiles: 2346.**
  - T1–T4 máx. 33.45 °C. Potencia total máx. 5.99 kW. Sin errores en los servidores de caudal y PWM; el de válvulas termina con el `TypeError` de apagado ya conocido.
- Caudal con comando de 400 L/h: 375.0 L/h; con 200 L/h: 215.1 L/h.
- Canales de corriente sin lecturas en 0 ni en fondo de escala. Medias con la resistencia encendida tras los 900 s: R1 9.33 A, R2 9.05 A, R3 9.17 A, R4 9.01 A, algo más altas que en VG y VD (probablemente tensión de red más alta en la tarde). Lecturas bajo 8 A: subida del transmisor tras cada encendido.
- Fracción del tramo útil con las cuatro encendidas: 9.4 %. No se calculó ninguna métrica de predicción.
- Registrada en `datos_campana/extension_corridas_validas.json` (F).

### Cierre del día 1 de la extensión

| Máscara | Corrida | Versión | K | Muestras útiles | T amb media (°C) |
|---|---|---|---|---|---|
| G | VG r1 | Xv1.1 | r12 | 2409 | 22.29 |
| D | VD r1 (intento 2) | Xv1.2 | r12 | 2343 | 22.77 |
| F | VF r1 | Xv1.2 | r12 | 2346 | 23.09 |

- Desviación 6: VD r1, intento 1, INV por falla de comunicación Modbus, no consumió N (P5-X v1.2 §8.1).
- Máscaras válidas: 3 de 8 (D, F, G). Siguiente: día 2, con K r13 y luego VL, VJ, VI.

## 2026-12-15

Día 2 de la extensión (P5-X v1.2, orden VL → VJ → VI). Cableado de la v1.10 sin cambios.

### K réplica 13 (07:37, P5-X v1.2, commit `a8c76b3`): **cumple** — K del día `[AUTOR, 2026-12-15]`

- Archivos: `P5Xv1.2_K_r13_run_18_Test_taken_at_2026-12-15_07-37-48_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_K_r13.txt` (de `output.txt`, commit `ce5a613` del banco), lecturas DIN en `prueba K replica 13, 15 12 2026.txt` (de `lecturas de sensores corrida K, réplica 13.txt`), logs en `logs_servidores_K_r13/`.
- Reposo de 301 s con todo apagado. Tramo de 690 s («Fin de la corrida K: 690 s»), 317 muestras. Caudal medio 294.8 L/h; T inlet 19.78 °C; T amb 21.31 °C. Muestreo de 2.17 s (mediana), máximo 3.0 s. Sin recalibrar (calibración del 27-11). Ningún aviso Modbus.

| | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| Sola: transmisor / DIN (A) | 9.86 / 9.70 | 9.24 / 9.24 | 9.51 / 9.48 | 9.34 / 9.08 |
| Sola: diferencia | +1.7 % | 0.0 % | +0.3 % | +2.9 % |
| Las 4: transmisor / DIN (A) | 9.74 / 9.54 | 9.23 / 9.23 | 9.43 / 9.33 | 9.31 / 9.13 |
| Las 4: diferencia | +2.1 % | 0.0 % | +1.1 % | +1.9 % |

- **Criterio cumplido** (8 de 8 dentro del 5 %; máximo 2.9 %, R4 sola). Calculado con `corriente_transmisor()` de `campana/tablas_p7.py`; lecturas DIN en `k_lecturas_din.csv` (`transcribir_din_k.py`, ahora r3–r13).
- Tensión de red más alta que en K r12: DIN 214–222 V con cada resistencia sola (K r12: 210–219 V); potencia con las 4 de 6.3 kW (K r12: 5.75 kW). Razón corriente/tensión igual a la de K r12 dentro de 1.3 %: las perillas no se movieron. Caudal con comando de 300 L/h: 294.8 L/h (K r12: 286.6 L/h), coherente con la tensión.
- Máscara K sin discrepancias. T1–T4 máx. 28.0 °C. Canales sin lecturas en 0 ni en fondo de escala. Logs: sin errores en caudal y PWM; válvulas termina con el `TypeError` de apagado ya conocido.
- Habilita VL, VJ y VI.

### VL réplica 1 (07:59, P5-X v1.2, commit `ce5a613`): **completa, válida** `[AUTOR, 2026-12-15]`

- Archivos: `P5Xv1.2_VL_r1_run_18_Test_taken_at_2026-12-15_07-59-00_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_VL_r1.txt` (de `output.txt`, commit `00dff63` del banco), logs en `logs_servidores_VL_r1/`. K del día: réplica 13 (cumple). Máscara L con `comando_V.csv`; primera del día 2. SHA-256 de `mascara_L.csv` del banco igual al de `campana/senales/`. Ningún aviso Modbus.
- Reposo de 389 s a 300 L/h, con las 4 resistencias apagadas en todas las muestras; pendiente de T4 en los 300 s previos −0.044 °C/min (V2). Inicio del tramo a las 08:05:44; termina a las 09:45:42 con «Fin de la corrida VL: 6000 s» y «Client stopped by user».
- T0 al inicio 19.72 °C; T amb al inicio 21.55 °C; **T amb media del tramo 21.99 °C** (tras los 900 s, 22.04 °C; rango 21.55–22.29 °C).
- Validez:
  - Muestreo de 2.18 s (mediana), máximo 3.17 s (en t = 47 s, dentro del transitorio descartado), sin huecos ni valores faltantes.
  - Consigna de caudal igual a `comando_V.csv` en todas las muestras, admitiendo el desfase de muestreo (≤ 4 s); solo la muestra de t = 0 conserva los 300 L/h del reposo.
  - Máscara L: 3 muestras distintas, en t = 0 (escalón desde el reposo apagado) y en t = 789.0 y 2026.8 s, 0.03 y 1.8 s después de una transición programada (retraso de muestreo). Estado y comando coinciden en todas las demás (V1).
  - V3: T amb media 21.99 °C frente a 23.94 °C, la media de IS e IP; diferencia 1.95 °C (± 5 °C).
  - Exclusiones de §3 tras los 900 s: 0 de 2340. Ninguna lectura de Flow1 sobre 420 L/h. **Muestras útiles: 2340.**
  - T1–T4 máx. 35.57 °C. Potencia total máx. 6.26 kW. Sin errores en los servidores de caudal y PWM; el de válvulas termina con el `TypeError` de apagado ya conocido.
- Caudal con comando de 400 L/h: 380.3 L/h (día 1: ≈ 375 L/h); con 200 L/h: 201.0 L/h. Coherente con la tensión de red más alta de K r13.
- Canales de corriente sin lecturas en 0 ni en fondo de escala. Medias con la resistencia encendida tras los 900 s: R1 9.59 A, R2 9.10 A, R3 9.43 A, R4 9.06 A, más altas que el día 1 por la tensión. Lecturas bajo 8 A: subida del transmisor tras cada encendido.
- Fracción del tramo útil con las cuatro encendidas: 2.9 %. No se calculó ninguna métrica de predicción.
- Registrada en `datos_campana/extension_corridas_validas.json` (L). Habilita VJ.

### VJ réplica 1 (09:55, P5-X v1.2, commit `00dff63`): **completa, válida** `[AUTOR, 2026-12-15]`

- Archivos: `P5Xv1.2_VJ_r1_run_18_Test_taken_at_2026-12-15_09-55-28_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_VJ_r1.txt` (de `output.txt`, commit `2a18df4` del banco), logs en `logs_servidores_VJ_r1/`. K del día: réplica 13 (cumple). Máscara J con `comando_V.csv`; segunda del día 2. SHA-256 de `mascara_J.csv` del banco igual al de `campana/senales/`. Ningún aviso Modbus.
- Reposo de 376 s a 300 L/h, con las 4 resistencias apagadas en todas las muestras; pendiente de T4 en los 300 s previos −0.042 °C/min (V2). Inicio del tramo a las 10:01:59; termina a las 11:41:57 con «Fin de la corrida VJ: 6000 s» y «Client stopped by user».
- T0 al inicio 19.56 °C; T amb al inicio 22.07 °C; **T amb media del tramo 22.21 °C** (tras los 900 s, 22.25 °C; rango 21.91–22.59 °C).
- Validez:
  - Muestreo de 2.17 s (mediana), máximo 2.59 s, sin huecos ni valores faltantes.
  - Consigna de caudal igual a `comando_V.csv` en todas las muestras, admitiendo el desfase de muestreo (≤ 4 s); solo la muestra de t = 0 conserva los 300 L/h del reposo.
  - Máscara J: 2 muestras distintas, en t = 0 (escalón desde el reposo apagado) y en t = 2.1 s (R4 aún sin marcar encendida; retraso de muestreo), ambas dentro del transitorio descartado. Estado y comando coinciden en todas las demás (V1).
  - V3: T amb media 22.21 °C frente a 23.94 °C, la media de IS e IP; diferencia 1.73 °C (± 5 °C).
  - Exclusiones de §3 tras los 900 s: 0 de 2337. Ninguna lectura de Flow1 sobre 420 L/h. **Muestras útiles: 2337.**
  - T1–T4 máx. 31.33 °C. Potencia total máx. 4.69 kW (máx. 3 resistencias a la vez). Sin errores en los servidores de caudal y PWM; el de válvulas termina con el `TypeError` de apagado ya conocido.
- Caudal con comando de 400 L/h: 379.9 L/h; con 200 L/h: 212.2 L/h (como VL).
- Canales de corriente sin lecturas en 0 ni en fondo de escala. Medias con la resistencia encendida tras los 900 s: R1 9.52 A, R2 9.10 A, R3 9.33 A, R4 9.02 A, coherentes con VL. Lecturas bajo 8 A: subida del transmisor tras cada encendido.
- Fracción del tramo útil con las cuatro encendidas: 0.0 %, como prevé la máscara J. No se calculó ninguna métrica de predicción.
- Registrada en `datos_campana/extension_corridas_validas.json` (J). Habilita VI.

### VI réplica 1 (11:46, P5-X v1.2, commit `2a18df4`): **completa, válida** `[AUTOR, 2026-12-15]`

- Archivos: `P5Xv1.2_VI_r1_run_18_Test_taken_at_2026-12-15_11-46-50_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_VI_r1.txt` (de `output.txt`, commit `204a761` del banco), logs en `logs_servidores_VI_r1/`. K del día: réplica 13 (cumple). Máscara I con `comando_V.csv`; tercera del día 2. SHA-256 de `mascara_I.csv` del banco igual al de `campana/senales/`. Ningún aviso Modbus.
- Reposo de 390 s a 300 L/h, con las 4 resistencias apagadas en todas las muestras; pendiente de T4 en los 300 s previos −0.045 °C/min (V2). Inicio del tramo a las 11:53:35; termina a las 13:33:33 con «Fin de la corrida VI: 6000 s» y «Client stopped by user».
- T0 al inicio 19.16 °C; T amb al inicio 22.54 °C; **T amb media del tramo 22.68 °C** (tras los 900 s, 22.72 °C; rango 22.30–23.02 °C).
- Validez:
  - Muestreo de 2.20 s (mediana), sin valores faltantes. **Un hueco de 12.1 s** en t = 1765–1777 s (12:22:59): ≈ 4–5 muestras perdidas de 2725 (≈ 0.2 %, V1 ≤ 2 %). La terminal no registra error, aviso Modbus ni excepción en ese intervalo: el lazo tardó 12 s en una vuelta y siguió. Causa no identificada (probablemente una lectura lenta resuelta por los reintentos internos de pymodbus, o una pausa del PC). Sin transiciones de la máscara entre t = 1750 y 1790 s; el comando de caudal varió solo entre 213 y 218 L/h en el hueco.
  - Consigna de caudal igual a `comando_V.csv` en todas las muestras, admitiendo el desfase de muestreo (≤ 4 s); solo la muestra de t = 0 conserva los 300 L/h del reposo.
  - Máscara I: 2 muestras distintas, en t = 0 (escalón desde el reposo apagado) y en t = 2.1 s (R4 aún sin marcar encendida; retraso de muestreo), ambas dentro del transitorio descartado. Estado y comando coinciden en todas las demás (V1).
  - V3: T amb media 22.68 °C frente a 23.94 °C, la media de IS e IP; diferencia 1.26 °C (± 5 °C).
  - Exclusiones de §3 tras los 900 s: 0 de 2305. Ninguna lectura de Flow1 sobre 420 L/h. **Muestras útiles: 2305.**
  - T1–T4 máx. 31.26 °C. Potencia total máx. 6.44 kW. Sin errores en los servidores de caudal y PWM; el de válvulas termina con el `TypeError` de apagado ya conocido.
- Caudal con comando de 400 L/h: 375.6 L/h; con 200 L/h: 209.2 L/h.
- Canales de corriente sin lecturas en 0 ni en fondo de escala. Medias con la resistencia encendida tras los 900 s: R1 9.55 A, R2 9.23 A, R3 9.39 A, R4 9.23 A. Lecturas bajo 8 A: subida del transmisor tras cada encendido.
- Fracción del tramo útil con las cuatro encendidas: 10.0 %. No se calculó ninguna métrica de predicción.
- Registrada en `datos_campana/extension_corridas_validas.json` (I).

### Cierre del día 2 de la extensión

| Máscara | Corrida | Versión | K | Muestras útiles | T amb media (°C) |
|---|---|---|---|---|---|
| L | VL r1 | Xv1.2 | r13 | 2340 | 21.99 |
| J | VJ r1 | Xv1.2 | r13 | 2337 | 22.21 |
| I | VI r1 | Xv1.2 | r13 | 2305 | 22.68 |

- Sin interrupciones. Máscaras válidas: 6 de 8 (D, F, G, I, J, L). Siguiente: día 3, con K r14 y luego VE, VH.

## 2026-12-16

Día 3 de la extensión (P5-X v1.2, orden VE → VH). Cableado de la v1.10 sin cambios.

### K réplica 14 (07:45, P5-X v1.2, commit `204a761`): **cumple** — K del día `[AUTOR, 2026-12-16]`

- Archivos: `P5Xv1.2_K_r14_run_18_Test_taken_at_2026-12-16_07-45-19_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_K_r14.txt` (de `output.txt`, commit `584eae0` del banco), lecturas DIN en `prueba K replica 14, 16 12 2026.txt` (de `lecturas de los sensores para corrida K replica 14.txt`), logs en `logs_servidores_K_r14/`.
- Reposo de 301 s con todo apagado. Tramo de 690 s («Fin de la corrida K: 690 s»), 310 muestras. Caudal medio 300.8 L/h; T inlet 20.08 °C; T amb 21.80 °C. Muestreo de 2.22 s (mediana), máximo 2.87 s. Sin recalibrar (calibración del 27-11). Ningún aviso Modbus.

| | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| Sola: transmisor / DIN (A) | 9.96 / 9.80 | 9.30 / 9.33 | 9.59 / 9.55 | 9.31 / 9.17 |
| Sola: diferencia | +1.6 % | −0.3 % | +0.5 % | +1.5 % |
| Las 4: transmisor / DIN (A) | 9.71 / 9.55 | 9.22 / 9.21 | 9.39 / 9.29 | 9.25 / 9.02 |
| Las 4: diferencia | +1.7 % | +0.1 % | +1.0 % | +2.5 % |

- **Criterio cumplido** (8 de 8 dentro del 5 %; máximo 2.5 %). Calculado con `campana/validez_k.py` (`corriente_transmisor()` de `tablas_p7.py`); lecturas DIN en `k_lecturas_din.csv` (`transcribir_din_k.py`, ahora r3–r14).
- Tensión DIN con cada resistencia sola 218–224 V (K r13: 214–222 V); potencia con las 4 de 6.3 kW (igual que K r13). Razón corriente/tensión igual a la de K r13 dentro de 0.9 %: las perillas no se movieron.
- Máscara K: 1 muestra distinta, en t = 631.9 s (R4 aún marcada encendida 1.9 s después de apagarse; retraso de muestreo, como en K r11 y K r12). T1–T4 máx. 28.4 °C. Canales sin lecturas en 0 ni en fondo de escala. Logs: sin errores en caudal y PWM; válvulas termina con el `TypeError` de apagado ya conocido.
- Habilita VE y VH.

### VE réplica 1 (08:05, P5-X v1.2, commit `584eae0`): **completa, válida** `[AUTOR, 2026-12-16]`

- Archivos: `P5Xv1.2_VE_r1_run_18_Test_taken_at_2026-12-16_08-05-27_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_VE_r1.txt` (de `output.txt`, commit `0481c6c` del banco), logs en `logs_servidores_VE_r1/`. K del día: réplica 14 (cumple). Máscara E con `comando_V.csv`; primera del día 3. SHA-256 de `mascara_E.csv` del banco igual al de `campana/senales/`. Ningún aviso Modbus.
- Reposo de 424 s a 300 L/h, con las 4 resistencias apagadas en todas las muestras; pendiente de T4 en los 300 s previos −0.048 °C/min (V2). Inicio del tramo a las 08:12:46 (t = 438.3 s); termina a las 09:52:45 con «Fin de la corrida VE: 6000 s» y «Client stopped by user».
- T0 al inicio 20.36 °C; T amb al inicio 22.18 °C; **T amb media del tramo 22.49 °C** (tras los 900 s, 22.53 °C; rango 22.18–22.94 °C).
- Validez:
  - Muestreo de 2.24 s (mediana), máximo 2.96 s; sin huecos sobre 3 s ni muestras perdidas (V1 ≤ 2 %).
  - Consigna de caudal igual a `comando_V.csv` en todas las muestras, admitiendo el desfase de muestreo (≤ 4 s); solo la muestra de t = 0 conserva los 300 L/h del reposo.
  - Máscara E: 3 muestras distintas, todas por retraso de muestreo: t = 0 (escalón desde el reposo apagado), t = 2007.6 s (R4 aún marcada encendida 1.55 s después de apagarse) y t = 4504.6 s (R4 aún sin marcar encendida 0.55 s después de encenderse). Estado y comando coinciden en todas las demás (V1).
  - V3: T amb media 22.49 °C frente a 23.94 °C, la media de IS e IP; diferencia 1.45 °C (± 5 °C).
  - Exclusiones de §3 tras los 900 s: 0 de 2268. Ninguna lectura de Flow1 sobre 420 L/h. **Muestras útiles: 2268.**
  - T1–T4 máx. 35.46 °C. Potencia total máx. 6.22 kW. Sin errores en los servidores de caudal y PWM; el de válvulas termina con el `TypeError` de apagado ya conocido.
- Caudal con comando de 400 L/h: 378.6 L/h; con 200 L/h: 207.2 L/h.
- Canales de corriente sin lecturas en 0 ni en fondo de escala. Medias con la resistencia encendida tras los 900 s: R1 9.57 A, R2 9.09 A, R3 9.39 A, R4 9.09 A. Lecturas bajo 8 A: subida del transmisor tras cada encendido.
- Fracción del tramo útil con las cuatro encendidas: 5.8 %. No se calculó ninguna métrica de predicción.
- Registrada en `datos_campana/extension_corridas_validas.json` (E).

### VH réplica 1 (09:58, P5-X v1.2, commit `0481c6c`): **completa, válida** `[AUTOR, 2026-12-16]`

- Archivos: `P5Xv1.2_VH_r1_run_18_Test_taken_at_2026-12-16_09-58-33_part_1.csv` (+ `.meta.json`, `part_2.csv`), terminal en `output_VH_r1.txt` (de `output.txt`, commit `06d4bdf` del banco), logs en `logs_servidores_VH_r1/`. K del día: réplica 14 (cumple). Máscara H con `comando_V.csv`; segunda y última del día 3. SHA-256 de `mascara_H.csv` del banco igual al de `campana/senales/`. Ningún aviso Modbus.
- Reposo de 365 s a 300 L/h, con las 4 resistencias apagadas en todas las muestras; pendiente de T4 en los 300 s previos −0.046 °C/min (V2). Inicio del tramo a las 10:04:51 (t = 378.8 s); termina a las 11:44:51 con «Fin de la corrida VH: 6000 s» y «Client stopped by user».
- T0 al inicio 20.28 °C; T amb al inicio 22.77 °C; **T amb media del tramo 22.94 °C** (tras los 900 s, 22.99 °C; rango 22.50–23.29 °C).
- Validez:
  - Muestreo de 2.24 s (mediana), máximo 2.79 s; sin huecos sobre 3 s ni muestras perdidas (V1 ≤ 2 %).
  - Consigna de caudal igual a `comando_V.csv` en todas las muestras, admitiendo el desfase de muestreo (≤ 4 s); solo la muestra de t = 0 conserva los 300 L/h del reposo.
  - Máscara H: 3 muestras distintas, todas por retraso de muestreo: t = 0 (escalón desde el reposo apagado), t = 1980.2 s (R4 aún marcada encendida 1.18 s después de apagarse) y t = 2998.9 s (R3 aún sin marcar encendida 0.89 s después de encenderse). Estado y comando coinciden en todas las demás (V1).
  - V3: T amb media 22.94 °C frente a 23.94 °C, la media de IS e IP; diferencia 1.00 °C (± 5 °C).
  - Exclusiones de §3 tras los 900 s: 0 de 2270. Ninguna lectura de Flow1 sobre 420 L/h. **Muestras útiles: 2270.**
  - T1–T4 máx. 34.59 °C. Potencia total máx. 6.00 kW. Sin errores en los servidores de caudal y PWM; el de válvulas termina con el `TypeError` de apagado ya conocido.
- Caudal con comando de 400 L/h: 378.5 L/h; con 200 L/h: 201.0 L/h.
- Canales de corriente sin lecturas en 0 ni en fondo de escala. Medias con la resistencia encendida tras los 900 s: R1 9.46 A, R2 9.04 A, R3 9.32 A, R4 8.98 A. Lecturas bajo 8 A: subida del transmisor tras cada encendido.
- Fracción del tramo útil con las cuatro encendidas: 2.7 %. No se calculó ninguna métrica de predicción.
- Registrada en `datos_campana/extension_corridas_validas.json` (H).

### Cierre del día 3 y de la campaña de la extensión

| Máscara | Corrida | Versión | K | Muestras útiles | T amb media (°C) |
|---|---|---|---|---|---|
| E | VE r1 | Xv1.2 | r14 | 2268 | 22.49 |
| H | VH r1 | Xv1.2 | r14 | 2270 | 22.94 |

- Sin interrupciones. **Máscaras válidas: 8 de 8 (D, E, F, G, H, I, J, L)**, una corrida cada una, en tres días (14 al 16-12), con K r12, r13 y r14 cumpliendo. Única desviación: la 6 (VD r1 intento 1, sin consumir N).
- Ninguna métrica de predicción calculada sobre la extensión hasta aquí. Siguiente: la evaluación única con `campana/evaluar_extension.py`.

### Evaluación única de la extensión: V5x cumple, **H1x no concluyente**, **A1x sostenido** `[AUTOR, 2026-12-16]`

- Corrida única de `campana/evaluar_extension.py` en modo normal, sobre las 8 corridas de `extension_corridas_validas.json`, después del cierre de la campaña (commit `b913686`). SHA-256 del script `05bf88c3…3da1e8`, igual al fijado el 10-12. Dependencias sin cambios: `estimar_modelos` `7e2e8dad…`, `evaluar_c0_c1` `69b82e90…`, `evaluar_v5` `09e6d222…`; modelos `d0299c04…`. Resultado en `campana/resultados/extension.json` (SHA-256 `cbb1acd238a602f00e64a9623bd67e0ceafaa87aee889803e906a4b6219326f8`). H = 1001 s; 1864 instantes t por máscara. El JSON registra `P5X: v1.1`, la etiqueta escrita en el script al fijarlo; la v1.2 solo agregó §8 (desviaciones) y no cambió el análisis.

| Máscara | Bilineal-suave | Bilineal-PRBS | FOPDT-PRBS | Persistencia | FIT_H PRBS | d | e = d − m | d1 | Error medio suave | Fracción 4 encendidas |
|---|---|---|---|---|---|---|---|---|---|---|
| D | 0.751 | 0.387 | 1.013 | 4.592 | 90.0 % | +0.363 | −0.137 | −0.626 | −0.573 | 5.2 % |
| E | 0.969 | 0.530 | 1.142 | 4.323 | 85.6 % | +0.439 | −0.061 | −0.612 | −0.595 | 4.9 % |
| F | 1.171 | 0.565 | 1.015 | 5.286 | 81.4 % | +0.606 | +0.106 | −0.450 | −1.033 | 8.0 % |
| G | 0.733 | 0.527 | 1.350 | 4.879 | 85.3 % | +0.205 | −0.295 | −0.823 | −0.286 | 4.8 % |
| H | 0.694 | 0.796 | 1.183 | 4.386 | 74.7 % | −0.102 | −0.602 | −0.386 | +0.144 | 2.3 % |
| I | 1.277 | 0.686 | 0.988 | 3.176 | 75.5 % | +0.591 | +0.091 | −0.302 | −1.135 | 8.4 % |
| J | 0.949 | 0.505 | 1.075 | 3.897 | 82.0 % | +0.445 | −0.055 | −0.571 | −0.578 | 0.0 % |
| L | 0.954 | 0.529 | 1.074 | 4.386 | 84.8 % | +0.425 | −0.075 | −0.545 | −0.710 | 2.5 % |

RMSE_H, d, e, d1 y error medio en °C. En las 8 máscaras M = R_p + 0.5, así que m = 0.500 °C.

- **V5x: cumple.** Media de R_p 0.566 °C frente a 4.366 °C de la persistencia; media de FIT_H 82.4 % (≥ 50 %).
- **H1x (n = 8): no concluyente.** ē = −0.128 °C, s = 0.229, u_A = 0.081, u_B = 0.055, u_comb = 0.098, t_{0.95, 7} = 1.895. Límite superior ē + t·u_comb = +0.057 °C (> 0, no sostenido); límite inferior −0.314 °C (≤ 0, no refutado). Máscaras con e ≤ 0: 6 de 8 (F e I por encima).
- **A1x: sostenido.** d̄1 = −0.539 °C, u_comb = 0.057 (u_A 0.057, u_B 0.006); intervalo [−0.648, −0.431] °C, límite superior < 0.
- **E3x (exploratorio):** Spearman entre e_k y la fracción con las cuatro encendidas +0.50, IC 95 % por bootstrap [−0.46, 0.98] (2000 remuestreos válidos).
- **E4x (exploratorio):** media del error medio del modelo suave −0.596 °C, IC 95 % [−0.933, −0.259] °C.
- **Sensibilidad con B y C (n = 10): no concluyente.** ē = −0.125 °C, u_comb = 0.086, t = 1.833; intervalo [−0.283, +0.032] °C. Mismo desenlace que el análisis principal.
- Desenlaces obtenidos aplicando de forma mecánica las reglas de P5-X §5. La interpretación y el estatus epistémico quedan para el autor.

### Análisis descriptivos posteriores a los datos: costo de predicción y lado operacional `[AUTOR, 2026-12-16]`

Hechos después de conocer la evaluación única de la extensión, a pedido del autor. El objetivo es dar una visión del balance entre la ganancia operacional de identificar con un comando suave y su costo para la predicción, que es la motivación de fondo del estudio. Ninguno es un claim, ninguno tiene umbral de decisión y ninguno cambia un desenlace (H1 = PAR, H1x no concluyente, A1 y A1x sostenidos). Si se usan en el artículo, se declaran como descriptivos y posteriores a los datos.

- **Costo de predicción sin el sesgo** (aritmética sobre `extension.json`, la misma cuenta que la Discusión ya usa para B y C): sin su error medio, el RMSE_H del modelo suave bajaría en promedio sobre D–L de 0.94 a ≈ 0.64 °C, frente a 0.57 °C del PRBS (≈ 4/5 de la brecha). En B y C, ≈ 1/3 de la brecha. El error medio del modelo suave fue negativo en B, C y 7 de 8 máscaras nuevas.
- **Lado operacional**: `campana/metricas_comando.py`, resultado en `campana/resultados/metricas_comando.json`. Usa solo los comandos de diseño `comando_IS.csv` y `comando_IP.csv` y el registro del servidor de la válvula (part_2) de IS r1 e IP r1. Según `server_reg_valve_1.py`, «Control Valve Signal 1» es el error de caudal en cada instante de control (cada 5 s), y el motor gira |error|·0.002 s en el sentido de su signo.

| Métrica (0–6000 s) | Suave | PRBS | PRBS/suave |
|---|---|---|---|
| Recorrido total del comando (L/h) | 1045 | 6600 | 6.3 |
| Cambios de sentido del comando | 7 | 32 | 4.6 |
| Tasa máxima realizada (L/h por s) | 1.8 | ≈ 38 | ≈ 20 |
| Varianza del comando sobre 1/(2π·233 s) | 30 % | 86 % | 2.9 |
| Tiempo de motor total (s) | 30.1 | 62.5 | 2.1 |
| Correcciones > 1 cuenta del caudalímetro (23.47 L/h) | 224 | 504 | 2.2 |
| Tiempo de motor en esas correcciones (s) | 14.4 | 52.4 | 3.6 |
| Cambios de sentido en esas correcciones | 8 | 33 | 4.1 |
| Cambios de sentido del motor, todos | 204 | 123 | 0.6 |
| Error de caudal medio / máximo (L/h) | 14.2 / 77 | 29.4 / 212 | 2.1 / 2.8 |

- La cuenta bruta de cambios de sentido del motor favorece al PRBS. Casi todos son el vaivén de una cuenta del medidor alrededor de la consigna. El umbral de una cuenta se justifica por la resolución del caudalímetro, y si se usa deben informarse ambas cifras.
- Cautelas: hay una sola corrida por rama (mismo día, máscara A). El tiempo de motor y las maniobras son indicadores indirectos del desgaste. El resultado depende del actuador y del lazo de caudal del banco.
- Se evaluó y se descartó (decisión del autor): una ANOVA como prueba, porque equivale a la prueba pareada y responde superioridad, no no inferioridad. También una descomposición de varianza entre réplicas y máscaras.

### Tasa mediana de cambio de T4 con la extensión (§2.5 ¶3) `[2026-12-16]`

- Calculada como la mediana de |pendiente| de T4 por mínimos cuadrados en ventanas móviles de 300 s, sobre t_corrida ≥ 0 de cada corrida válida. Con este cálculo, el Estudio 1 da 0.50–0.67 °C/min (el texto anterior decía 0.49–0.68; la diferencia es de detalle del cálculo original, no registrado) y la extensión da 0.54–0.80 °C/min (VD 0.80, VE 0.78, VF 0.64, VG 0.75, VH 0.55, VI 0.72, VJ 0.54, VL 0.56). El manuscrito dice ahora «0.5–0.8 °C/min … ten to sixteen times the limit».

### E2 en la extensión: tampoco evaluable `[2026-12-16]`

- Con el cálculo de `evaluar_c0_c1.py` (caudal medio en [t, t + H] de cada instante), las 8 corridas de la extensión tienen sus 1864 instantes entre 299 y 352 L/h, ninguno en 200–267 L/h, porque repiten el comando de validación. Solo se calculó el caudal medio, ninguna métrica de predicción. Se agrega al final de §3.4.

### Reguladores de ángulo de fase y caída de potencia `[AUTOR, 2026-12-17]`

- El autor confirma que el ajuste de los reguladores de ángulo de fase quedó fijo durante toda la campaña, incluida la extensión (14–16 de diciembre). También confirma que la caída de potencia de cada resistencia, de 1.5–1.6 kW sola a 1.3–1.4 kW con las cuatro encendidas, se debe solo a la caída de tensión de la red, como dice P5. El regulador fija el nivel de la potencia, pero no produce la variación. Se corrige §2.1 ¶2, que atribuía la caída a «two causes».

### Lectura de temperatura: transmisores de cabezal y rango de 0–50 °C `[AUTOR, 2026-12-17]`

- El autor confirma que cada PT100 tiene un transmisor de cabezal con salida de 4–20 mA, y que esa señal la lee una tarjeta de entradas de corriente montada sobre la Raspberry Pi. P5 la llama «tarjeta RTD»; el manuscrito decía «RTD input board» y ahora dice «current-input board». P5 no se modifica.
- Los transmisores se configuraron para 0–50 °C con el fin de ganar resolución, aunque admiten un rango más amplio. El autor no sabe si la ganancia de resolución es apreciable, así que el manuscrito solo declara la intención.

### Bootstrap con el retardo fijo: razón `[AUTOR, 2026-12-17]`

- El bootstrap por bloques reajusta cada remuestreo partiendo de los parámetros estimados y con el retardo fijo en su óptimo. Esto se decidió el 2026-11-04 (P5 v1, «partiendo del óptimo») y el 2026-12-03 (P8 del encabezado de `estimar_modelos.py`, «d fijo en el óptimo de la rama»), pero la razón no se registró entonces. El autor confirma hoy que fue el costo de cálculo: repetir la grilla de 91 retardos con 10 inicios en cada uno de los 200 remuestreos multiplicaría el cálculo unas 900 veces.
- Consecuencia que se declara en el manuscrito: los intervalos de C_i, g_i y h_i no incluyen la incertidumbre del retardo. El perfil de costo por retardo que ya guardaba `estimacion.json` es plano cerca del óptimo (±8.8 s suben el costo un 3 % en la rama suave y un 6 % en la PRBS), así que el retardo no está muy bien determinado y no se usa ese argumento para justificar el θ fijo.

### FOPDT sin T0 ni T_amb: razón del autor `[AUTOR, 2026-12-17]`

- El autor explica que T0 y T_amb no son entradas del FOPDT porque no se pueden manipular en el banco y varían muy poco, así que no hay variación suficiente para estimar sus ganancias. P5 §5.0 (2026-12-03) registraba otra razón, que se mantiene: fijar la ganancia de T_amb con h y C del bilineal haría depender al FOPDT del modelo con que se compara.
- Comprobación descriptiva en la corrida IP desde los 900 s, sin métricas de predicción: T0 con rango de 1.06 °C (desv. 0.15 °C), T_amb con 0.49 °C (desv. 0.11 °C), frente a 16.6 °C de T4 (desv. 3.07 °C). En IS: T0 2.80 °C, T_amb 0.51 °C, T4 13.6 °C.
- El bilineal sí las usa sin parámetros nuevos, porque entran por el balance de energía, con ρ·cp·V̇ y h_i.

### Controlador de referencia del límite suave y conmutación de las máscaras `[AUTOR, 2026-12-17]`

- El autor precisa que el límite de 2 L/h por segundo es la mayor velocidad de cambio del caudal que produce, en operación normal, el controlador de temperatura del banco, que mide T4 y manipula el caudal de entrada. El manuscrito decía «flow controller» y lo llamaba PI de caudal; ahora dice «temperature controller». La validación reproduce una secuencia registrada con ese mismo controlador. Se quitó la abreviatura PI del texto, de la Fig. 1 y de la Fig. 4c.
- El autor confirma que las máscaras conmutan cada resistencia por separado para que el efecto de cada una se pueda distinguir del de las demás.

### Razones del orden de las corridas y de las mesetas `[AUTOR, 2026-12-17]`

- El autor confirma tres razones que P5 no registraba. El orden de las corridas a caudal fijo se sorteó para que una deriva del día no se confundiera con el efecto del caudal. Las mesetas de 1200 s, unas cinco constantes de tiempo, sirven para que T4 se estabilice. El orden de las identificaciones se sorteó para que ninguna rama tuviera ventaja por correr primero.

### Origen de los 233 s y los 62 s `[AUTOR, 2026-12-17]`

- La constante de tiempo dominante (233 s) y el tiempo muerto (61.8 s) del canal caudal→T4 salen de ajustar un solo FOPDT a la respuesta sumada de los cuatro paneles a un escalón de caudal de 500 a 400 L/h. Están en la versión del 4 de noviembre del artículo del banco (repositorio paper-banco-prueba2026, commit e1ca035, línea 361), que P0 cita; se verificó en modo de solo lectura. Ese artículo advertía que los 233 s están dominados por la constante anómala de 466.4 s del panel 1. El autor confirma el origen.
- El FOPDT identificado en este estudio da τ = 107 s y un retardo de 24.2 s para el canal de caudal. El autor decide mencionar la diferencia en las limitaciones (§4.1, pendiente).

### Factor de cobertura de la regla de H1 `[AUTOR, 2026-12-17]`

- Al revisar §2.5 se notó que la regla pre-especificada de H1 compara d̄ ± u_comb (factor de cobertura 1), mientras que A3 usa un intervalo expandido con k = 2. El autor confirma que no hubo una razón registrada para la diferencia y decide reconocerlo en las limitaciones. La regla no cambia y no se recalcula nada con k = 2.

### §2.5 revisada: razones confirmadas por el autor `[AUTOR, 2026-12-17]`

- El umbral FIT_H ≥ 50 % de V5 se fijó por criterio, sin otra razón que su significado (un error de la mitad de la variabilidad de T4).
- La razón de E2 (en el tercio inferior del caudal la ganancia es mayor y un comando suave podría identificar peor la dinámica) sale de la motivación de P0 y el autor la confirma.
- Se mantiene la huella SHA-256 de los programas en el texto, explicada con palabras, condicionada a publicar los programas sin cambios en un repositorio de datos (Zenodo o Mendeley Data).

### Razón de la tolerancia de 5 °C en la validación `[AUTOR, 2026-12-17]`

- El autor confirma que la tolerancia de ± 5 °C en la temperatura ambiente de la validación es más amplia que la de las identificaciones porque la temperatura ambiente cambia más entre días distintos que dentro de un mismo día. El texto anterior daba otra razón, que no calzaba («so that the weather of a given day would not be confounded with a mask»). Esa confusión la evita la alternancia de las máscaras entre días, no la tolerancia.

### §2.8 omitida y nota de la desviación 4 completada `[AUTOR, 2026-12-17]`

- El autor decide omitir la sección «Pre-specification and deviations» (antes §2.9), porque su contenido ya está repartido en §2.5, §2.6, §2.7, la Tabla 2 y la Tabla S3.
- A propuesta de Claude, la nota de la desviación 4 en la Tabla 2 ahora dice que el cambio de estructura del modelo se decidió después de probar el código de estimación con los datos de identificación, antes de congelar los modelos y de adquirir la validación. Antes decía solo «before estimation».

### Sin corrida adicional a caudal bajo para E2 `[AUTOR, 2026-12-18]`

- El autor decide no hacer una corrida adicional para explorar el tercio inferior del caudal (200–267 L/h). E2 queda no evaluable. En el texto se declara como alcance (rango de caudal cubierto por la validación) y no como algo pendiente, porque es exploratoria y ninguna conclusión depende de ella (pedido del autor, 18-12).
- Consideraciones que se le presentaron:
  - una corrida sola no basta, y lo mínimo creíble serían tres réplicas con mesetas alternadas;
  - E2 tal como está definida confunde el efecto del comando con la mayor ganancia a caudal bajo, que afecta a todos los modelos, así que lo informativo sería una E2x nueva sobre la diferencia suave − PRBS, pre-especificada;
  - a 200 L/h con cuatro resistencias, la salida queda cerca del corte de 48 °C;
  - el diseño, las corridas y la redacción tendrían que caber antes del desarme del banco (11-01-2027);
  - ningún resultado confirmatorio depende de E2.

### Discusión con las limitaciones integradas y lectura de la banda de decisión `[AUTOR, 2026-12-18]`

- El autor decide integrar las limitaciones en la Discusión, junto al resultado que cada una acota, en vez de una sección aparte. Quedan señaladas en la prosa, sin notas al pie ni cursivas. El título vuelve a ser «Discussion and limitations».
- El autor pide mostrar cómo cambia el desenlace con la banda de decisión. Es aritmética posterior a los datos, hecha sobre cifras ya publicadas, y no cambia ningún desenlace oficial:
  - con una banda cercana al 95 % (≈ 2u), H1 quedaría sin decidir también en la máscara C (extremo superior 0.30 + 0.24 = 0.54 °C > 0.5);
  - con la banda de H1 (1u, ≈ 68 %), la extensión no sería peor (cota superior −0.128 + 0.098 = −0.030 °C < 0);
  - ninguna banda muestra que el modelo suave sea peor (los extremos inferiores de B, C y la extensión quedan bajo el margen).
- A pedido del autor, la frase sobre k = 1 frente a k = 2 ya no dice «sin una razón para esa diferencia». Dice que la regla se fijó antes de los datos. Si un revisor pregunta, la respuesta honesta sigue siendo que no quedó registrada una razón.
- El antiguo primer párrafo de la Discusión, con las cifras de A3, A1 y A1x, pasa a la sección de Conclusiones como material para el autor.

### Paquete de datos actualizado para su publicación `[AUTOR, 2026-12-18]`

- El paquete `paquete_datos/` (armado el 9-12) se actualizó con la extensión: 12 corridas del 14 al 16-12 (K r12 a r14, VD a VL y el intento inválido de VD), máscaras D a L, las dos versiones del diseño de la extensión, los scripts y resultados de su evaluación y las métricas operacionales posteriores. Se dejaron fuera `estimacion_rapida.json` (prueba rápida del código) y `extension_estado.md` (nota interna).
- Decisiones del autor: incluir el código, las corridas inválidas y piloto, y esta bitácora completa, en español.
- Las 19 huellas SHA-256 de la tabla suplementaria de la pre-especificación coinciden con los archivos del paquete. Ningún archivo crudo del 9-12 cambió.
- Reproducción en una copia limpia: siete de los ocho archivos de resultados se regeneraron idénticos, byte a byte. `metricas_comando.json` difiere solo en la cifra 17 de un valor, por la versión de NumPy. No se interpretó ni se recalculó ningún desenlace: solo se comparó que los archivos fueran iguales.
- Revisión de datos personales: no hay correos, rutas de usuario ni claves. Aparecen dos IP privadas del laboratorio y el nombre genérico del computador «PC2». No se modificó nada, para no alterar las huellas.
- El README explica la correspondencia entre los nombres del artículo y los códigos internos (H1 = C0, A1 = C1, A2 = C2, A3 = C7, E1 = C3, E2 = C4), que esta bitácora empieza el 30-11 y que «pre-registro» en los documentos internos equivale a «pre-specified».
- Pendiente: elegir la plataforma (Zenodo o Mendeley Data), confirmar las licencias con los coautores, completar autores y contacto, y escribir la sección de disponibilidad de datos del artículo con el DOI.
- Más tarde el mismo día, a pedido del autor, la carpeta principal del paquete pasó de `paquete_datos/` a `smooth_vs_prbs_dataset/`. Las carpetas internas conservan sus nombres en español, porque los scripts congelados las usan y cambiarlas alteraría sus huellas.
