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
