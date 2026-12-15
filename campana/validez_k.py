"""Chequeo diario de corriente K (P5 v1.4 §2.1, criterio: 8 de 8 dentro del 5 %) y validez de la corrida K.

Uso:
    python validez_k.py <n de réplica>        # p. ej. 14

Antes de usarlo:
  1. Copiar a datos_campana/crudos/ el part_1 (+ .meta.json, part_2) de K r<n> y la transcripción DIN como
     «prueba K replica <n>, <dd> <mm> <aaaa>.txt».
  2. Ampliar el rango de campana/transcribir_din_k.py a <n> y correrlo (agrega 8 filas a k_lecturas_din.csv).

Requiere numpy (ver datos_campana/extension_estado.md). Usa corriente_transmisor() de tablas_p7.py, la misma
función que K r3–r13. Imprime la tabla transmisor / DIN, tensiones, potencia con las 4, razón corriente/tensión
(para ver si se movieron las perillas), caudal, reposo, muestreo y discrepancias de máscara.
"""
import csv
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "campana"))
from tablas_p7 import corriente_transmisor  # noqa: E402

CRUDOS = RAIZ / "datos_campana" / "crudos"


def main(n):
    f = next(CRUDOS.glob(f"P5*_K_r{n}_run_18_*_part_1.csv"))
    din = {(r["etapa"], int(r["resistencia"])): r
           for r in csv.DictReader(open(RAIZ / "datos_campana" / "k_lecturas_din.csv", encoding="utf-8"))
           if int(r["replica"]) == n}
    if len(din) != 8:
        sys.exit(f"k_lecturas_din.csv no tiene las 8 lecturas de K r{n}: correr transcribir_din_k.py")
    tr = corriente_transmisor(f)
    print(f"K r{n}: {f.name}")
    peor = 0
    for etapa in ("sola", "las4"):
        celdas = []
        for k in range(4):
            a = float(din[(etapa, k + 1)]["A"])
            d = 100 * (tr[etapa][k] / a - 1)
            peor = max(peor, abs(round(d, 1)))
            celdas.append(f"R{k + 1} {tr[etapa][k]:.2f}/{a:.2f} ({d:+.1f} %)")
        print(f"  {etapa:5s} transmisor/DIN: " + " | ".join(celdas))
    print(f"  Máxima diferencia {peor:.1f} % -> {'CUMPLE' if peor <= 5 else 'NO CUMPLE'} (límite 5 %)")
    V = [int(din[("sola", k)]["V"]) for k in range(1, 5)]
    print(f"  Tensión DIN con cada una sola: {V} V; potencia DIN con las 4: "
          f"{sum(float(din[('las4', k)]['kW']) for k in range(1, 5)):.2f} kW")
    print("  Corriente/tensión con cada una sola (mA/V; comparar con la K anterior): "
          f"{[round(float(din[('sola', k)]['A']) / int(din[('sola', k)]['V']) * 1000, 2) for k in range(1, 5)]}")

    rows = list(csv.DictReader(open(f, encoding="utf-8")))
    g = lambda c: np.array([float(r[c]) for r in rows])
    e = np.array([r["fase"] == "ensayo" for r in rows])
    tt, tc = g("time (s)"), g("t_corrida (s)")
    st = np.array([[int(r[f"hr{k}-state"]) for k in range(1, 5)] for r in rows])
    dt = np.diff(tt[e])
    print(f"  Reposo {tt[e][0] - tt[~e][0]:.0f} s, todo apagado: {bool((st[~e] == 0).all())}; tramo {e.sum()} muestras, "
          f"último t_corrida {tc[-1]:.1f} s; muestreo mediana {np.median(dt):.2f} s, máx. {dt.max():.2f} s")
    print(f"  Caudal medio {g('Flow1')[e].mean():.1f} L/h; T inlet {g('T inlet')[e].mean():.2f} °C; "
          f"T amb {g('T amb')[e].mean():.2f} °C; T1–T4 máx. {max(g(c)[e].max() for c in ['Tp1', 'Tp2', 'Tp3', 'Tp4']):.1f} °C")
    m = np.loadtxt(RAIZ / "campana" / "senales" / "mascara_K.csv", delimiter=",", skiprows=1)
    for j in np.where(e)[0]:
        k = np.searchsorted(m[:, 0], tc[j], side="right") - 1
        if tc[j] > 0 and (m[k, 1:5].astype(int) != st[j]).any():
            print(f"  Máscara distinta en t = {tc[j]:.1f} s: {st[j].tolist()} frente a {m[k, 1:5].astype(int).tolist()} "
                  f"({tc[j] - m[k, 0]:.1f} s desde la transición)")
    cnt = np.array([[float(r[f"Current sensor {k}"]) / 0.02 for k in range(1, 5)] for r in rows])[e]
    print(f"  Lecturas de corriente en 0 con la resistencia encendida: {int(((cnt <= 2) & (st[e] == 1)).sum())}; "
          f"en fondo de escala: {int((cnt >= 990).sum())}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(int(sys.argv[1]))
