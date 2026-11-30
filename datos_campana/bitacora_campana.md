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
- Esos servidores se ejecutan desde `C:/Users/PC2/OneDrive/Documents/Códigos Sistema de Control/` (repositorio original), no desde el worktree de la campaña; el `commit` del meta no los cubre.

### Decisión del autor sobre reintentos `[AUTOR, 2026-11-30]`

Los intentos fallidos de la piloto P **no consumen N** (§7 de P5, N = 1 por corrida planificada). Motivos: P y PS son piloto y no entran al E-set (encabezado de P5); en la metodología los reintentos se cuentan por corridas INV, que son corridas del E-set que violan V1–V4; y ninguno de los dos intentos alcanzó a producir σ_T4, por lo que repetir no permite elegir un resultado. Es una interpretación del texto congelado: N y su alcance no cambian, y no se emite una nueva versión de P5. Los intentos quedan reportados en esta bitácora.
