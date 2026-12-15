"""Validez de una corrida de validación de la extensión (P5-X): V1–V4, máscara, comando, huecos, caudal y corrientes.

Uso:
    python validez_extension.py <CSV part_1> <letra de máscara>
    python validez_extension.py ../banco-control-identificacion/P5Xv1.2_VE_r1_..._part_1.csv E

Requiere numpy (el .venv de este repositorio no lo tiene; ver datos_campana/extension_estado.md).
Lee las señales de campana/senales/ (comando_V.csv y mascara_<letra>.csv). No calcula ninguna métrica de
predicción: solo los datos que la bitácora registra para que el autor clasifique la corrida.

Reúne los chequeos hechos a mano en VG, VD, VF, VL, VJ y VI (14 y 15-12-2026):
  - V1: muestreo (mediana, máximo, huecos > 3 s con su instante), comando igual al archivo admitiendo el desfase
    de muestreo (la consigna registrada debe coincidir con el archivo en algún instante de los 4 s previos),
    discrepancias de máscara con su desfase desde la última transición programada, T1–T4 máx. (< 48 °C).
  - V2: pendiente de T4 por mínimos cuadrados en los 300 s previos al tramo (|·| < 0.05 °C/min); duración del
    reposo y si las 4 resistencias estuvieron apagadas en todo el reposo.
  - V3: T amb media del tramo frente a 23.94 °C, la media de IS e IP (± 5 °C).
  - V4: exclusiones de §3 tras los 900 s (≤ 5 %) y muestras útiles.
  - Caudal medido con comando de 400 y 200 L/h; corrientes medias con cada resistencia encendida (calibración del
    27-11); lecturas en 0 o en fondo de escala; potencia máxima; fracción del tramo útil con las 4 encendidas.
"""
import csv
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
SENALES = RAIZ / "campana" / "senales"
S_CAL = np.array([37.31, 42.88, 38.75, 37.87])   # calibración de corriente del 27-11 (cuentas/A)
N0_CAL = np.array([5.05, 4.15, 4.22, 4.05])      # cuentas a corriente nula
R_OHM = np.array([17.2, 17.7, 17.6, 17.6])       # resistencias en caliente usadas en validez_identificacion.py
TAMB_ID = 23.94                                  # media de T amb de IS e IP (V3)


def main(ruta, letra):
    rows = list(csv.DictReader(open(ruta, encoding="utf-8")))
    g = lambda c: np.array([float(r[c]) for r in rows])
    e = np.array([r["fase"] == "ensayo" for r in rows])
    ie, ir = np.where(e)[0], np.where(~e)[0]
    tt, tc = g("time (s)"), g("t_corrida (s)")
    st = np.array([[int(r[f"hr{k}-state"]) for k in range(1, 5)] for r in rows])
    print(f"Archivo: {Path(ruta).name}  (máscara {letra})")
    print(f"Tramo: inicio {rows[ie[0]]['date'][:19]} (t = {tt[ie[0]]:.1f} s), fin {rows[-1]['date'][:19]}, "
          f"último t_corrida {tc[-1]:.1f} s, {e.sum()} muestras")

    # V2 y reposo
    T4 = g("Tp4")
    w = ir[tt[ir] >= tt[ie[0]] - 300]
    pend = np.polyfit(tt[w], T4[w], 1)[0] * 60
    print(f"V2: pendiente de T4 en los 300 s previos {pend:+.4f} °C/min ({'cumple' if abs(pend) < 0.05 else 'NO CUMPLE'}); "
          f"reposo {tt[ie[0]] - tt[ir[0]]:.0f} s, 4 apagadas en todo el reposo: {bool((st[ir] == 0).all())}")

    # V1: muestreo
    dt = np.diff(tt[ie])
    huecos = [(round(float(tc[ie[j]]), 1), round(float(dt[j]), 2), rows[ie[j]]["date"][11:19]) for j in np.where(dt > 3)[0]]
    print(f"V1 muestreo: mediana {np.median(dt):.2f} s, máximo {dt.max():.2f} s; intervalos > 3 s (t, dt, hora): {huecos}")
    perdidas = sum(max(0, round(d / np.median(dt)) - 1) for d in dt)
    print(f"   muestras perdidas estimadas: {perdidas} ({100 * perdidas / (e.sum() + perdidas):.2f} %, límite 2 %)")

    # V1: comando con desfase de muestreo ≤ 4 s
    c = np.loadtxt(SENALES / "comando_V.csv", delimiter=",", skiprows=1)
    sp = g("sp F1")
    fuera = []
    for j in ie:
        ts = np.arange(max(tc[j] - 4, 0), tc[j] + 1e-9, 0.1)
        if not np.any(np.abs(np.interp(ts, c[:, 0], c[:, 1]) - sp[j]) < 0.5):
            fuera.append(round(float(tc[j]), 1))
    print(f"V1 comando: muestras fuera del archivo (tolerancia 4 s): {fuera}  (se espera solo t = 0)")

    # V1: máscara
    m = np.loadtxt(SENALES / f"mascara_{letra}.csv", delimiter=",", skiprows=1)
    dis = []
    for j in ie:
        k = np.searchsorted(m[:, 0], tc[j], side="right") - 1
        if (m[k, 1:5].astype(int) != st[j]).any():
            dis.append((round(float(tc[j]), 2), st[j].tolist(), m[k, 1:5].astype(int).tolist(), round(float(tc[j] - m[k, 0]), 2)))
    print(f"V1 máscara: {len(dis)} muestras distintas (t, registrado, máscara, s desde la transición):")
    for d in dis:
        print("   ", d)

    # Temperaturas, exclusiones (§3), V3, V4
    Tc = ["Tp1", "Tp2", "Tp3", "Tp4", "T inlet"]
    TT = np.array([g(x)[e] for x in Tc]).T
    F, spe = g("Flow1")[e], sp[e]
    cnt = np.array([[float(r[f"Current sensor {k}"]) / 0.02 for k in range(1, 5)] for r in rows])[e]
    I = (cnt - N0_CAL) / S_CAL
    bad = ((TT < 0) | (TT > 100)).any(1) | (F < 0) | (F > 500) | (I > 20).any(1) | (F > 420) | (spe > 400)
    u = tc[e] >= 900
    print(f"V1 T1–T4 máx. {TT[:, :4].max():.2f} °C (corte a 48 °C)")
    Ta, T0 = g("T amb")[e], g("T inlet")[e]
    print(f"V3: T amb media del tramo {Ta.mean():.2f} °C (tras 900 s {Ta[u].mean():.2f}; rango {Ta.min():.2f}–{Ta.max():.2f}); "
          f"diferencia con {TAMB_ID} °C: {Ta.mean() - TAMB_ID:+.2f} °C ({'cumple' if abs(Ta.mean() - TAMB_ID) <= 5 else 'NO CUMPLE'})")
    print(f"   T0 al inicio {T0[0]:.2f} °C; T amb al inicio {Ta[0]:.2f} °C")
    print(f"V4: tras 900 s, {u.sum()} muestras, excluidas {bad[u].sum()} ({100 * bad[u].mean():.2f} %, límite 5 %), "
          f"Flow1 > 420 L/h: {(F[u] > 420).sum()}; muestras útiles {(u & ~bad).sum()}")

    # Caudal y corrientes
    s4, s2 = u & (spe == 400), u & (spe == 200)
    print(f"Caudal: comando 400 L/h -> Flow1 {F[s4].mean():.1f} L/h; comando 200 L/h -> {F[s2].mean():.1f} L/h")
    on = st[e] == 1
    for k in range(4):
        x = I[on[:, k] & u, k]
        ext = ((cnt[on[:, k] & u, k] <= 2) | (cnt[on[:, k] & u, k] >= 990)).sum()
        print(f"R{k + 1} encendida tras 900 s: media {x.mean():.2f} A, mín {x.min():.2f}, máx {x.max():.2f}; "
              f"lecturas en 0 o fondo de escala: {ext}")
    Q = (st[e] * R_OHM * I ** 2).sum(1) / 1000
    print(f"Potencia total máx. {Q.max():.2f} kW; fracción del tramo útil con las 4 encendidas {(on[u]).all(1).mean() * 100:.1f} %")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2].upper())
