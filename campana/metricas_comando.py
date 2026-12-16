"""Métricas descriptivas de agresividad de los dos comandos de identificación (suave e PRBS) y del esfuerzo de la válvula.

Uso: python metricas_comando.py

Análisis descriptivo posterior a los datos (2026-12-16), pedido por el autor para cuantificar el lado operacional del
balance entre la ganancia en cómo se obtienen los datos y el costo de predicción. No es un claim ni una prueba: no
tiene umbral de decisión ni cambia ningún desenlace.

Entradas (sin datos nuevos):
  - campana/senales/comando_IS.csv y comando_IP.csv: comandos de diseño, 1 s, 0–6000 s.
  - datos_campana/crudos/P5v1.7_I{S,P}_r1_*_part_2.csv: registro del servidor de la válvula. «Control Valve Signal 1»
    es el error de caudal (consigna − medido, L/h) en cada instante de control, y 0 entre instantes. En cada instante
    con error ≠ 0, server_reg_valve_1.py (control_valve) mueve el motor de la válvula durante |error|·0.002 s, en el
    sentido del signo del error. De ahí: arranques del motor, tiempo de motor encendido y cambios de sentido.
  - part_1.csv de las mismas corridas, solo para alinear el reloj del servidor con t_corrida.
Ventana: t_corrida de 0 a 6000 s (toda la prueba, incluido el transitorio, porque el desgaste ocurre igual).
Salida: campana/resultados/metricas_comando.json e impresión de la tabla.
"""
import csv
import glob
import json
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
SEN = RAIZ / "campana" / "senales"
CRUDOS = RAIZ / "datos_campana" / "crudos"
SALIDA = RAIZ / "campana" / "resultados" / "metricas_comando.json"
TAU = 233.0                     # constante de tiempo dominante caudal→T4 (s), la de §2.4 del manuscrito
F_C = 1 / (2 * np.pi * TAU)     # frecuencia de corte del canal dominante (Hz)
KC_MOTOR = 0.002                # s de motor por L/h de error (server_reg_valve_1.py, control_valve)
RESOLUCION = 23.47              # resolución del caudalímetro (L/h)


def comando(nombre):
    m = np.loadtxt(SEN / f"comando_{nombre}.csv", delimiter=",", skiprows=1)
    t, sp = m[:, 0], m[:, 1]
    sel = (t >= 0) & (t <= 6000)
    t, sp = t[sel], sp[sel]
    d = np.diff(sp)
    mov = d != 0
    signos = np.sign(d[mov])
    # cambios de sentido: el comando pasa de subir a bajar o al revés (ignorando tramos constantes)
    inversiones = int(np.sum(signos[1:] != signos[:-1]))
    # niveles: tramos constantes de al menos 10 s
    espectro = np.abs(np.fft.rfft(sp - sp.mean())) ** 2
    f = np.fft.rfftfreq(len(sp), d=1.0)
    return {"recorrido_total_L_h": float(np.abs(d).sum()),
            "tasa_max_L_h_por_s": float(np.abs(d).max()),
            "fraccion_tiempo_en_cambio": float(mov.mean()),
            "inversiones_de_sentido": inversiones,
            "desviacion_estandar_L_h": float(sp.std()),
            "fraccion_varianza_sobre_f_c": float(espectro[f > F_C].sum() / espectro[1:].sum())}


def valvula(nombre):
    p1 = glob.glob(str(CRUDOS / f"P5v1.7_{nombre}_r1_run_18_*_part_1.csv"))[0]
    p2 = p1.replace("part_1", "part_2")

    def fl(v):
        try:
            return float(v)
        except (TypeError, ValueError):
            return None
    filas = [(fl(r["time (s)"]), fl(r["t_corrida (s)"])) for r in csv.DictReader(open(p1, encoding="utf-8"))]
    filas = [x for x in filas if x[1] is not None and x[1] >= 0]
    desfase = filas[0][0] - filas[0][1]
    a = np.genfromtxt(p2, delimiter=",", skip_header=1, usecols=(1, 2))
    t = a[:, 0] - desfase
    sel = (t >= 0) & (t <= 6000)
    e = a[sel, 1]
    act = e[e != 0]
    s = np.sign(act)
    return {"archivo_part_2": Path(p2).name,
            "arranques_motor": int(act.size),
            "tiempo_motor_s": float(np.abs(act).sum() * KC_MOTOR),
            "inversiones_motor": int(np.sum(s[1:] != s[:-1])),
            # correcciones mayores que una cuenta del caudalímetro (resolución 23.47 L/h, §2.2): las menores son el
            # vaivén del lazo alrededor de la consigna por la cuantización de la medición
            "arranques_sobre_resolucion": int(np.sum(np.abs(act) > RESOLUCION)),
            "tiempo_motor_sobre_resolucion_s": float(np.abs(act[np.abs(act) > RESOLUCION]).sum() * KC_MOTOR),
            "inversiones_sobre_resolucion": int(np.sum(np.diff(np.sign(act[np.abs(act) > RESOLUCION])) != 0)),
            "error_caudal_abs_medio_L_h": float(np.abs(act).mean()),
            "error_caudal_abs_max_L_h": float(np.abs(act).max())}


def main():
    res = {"nota": "descriptivo, posterior a los datos (2026-12-16); sin umbral ni desenlace",
           "tau_s": TAU, "f_c_Hz": F_C, "kc_motor_s_por_L_h": KC_MOTOR,
           "suave": {"comando": comando("IS"), "valvula": valvula("IS")},
           "prbs": {"comando": comando("IP"), "valvula": valvula("IP")}}
    SALIDA.write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for bloque in ("comando", "valvula"):
        print(f"--- {bloque}")
        for k in res["suave"][bloque]:
            a, b = res["suave"][bloque][k], res["prbs"][bloque][k]
            if isinstance(a, str):
                continue
            r = f"  PRBS/suave = {b / a:.1f}" if a else ""
            print(f"  {k:32s} suave {a:10.3f}   PRBS {b:10.3f}{r}")
    print(f"Guardado en {SALIDA}")


if __name__ == "__main__":
    main()
