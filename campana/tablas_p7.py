"""Tabla T3 del F-set de P7 (RMSE_H por réplica), impresa como LaTeX para pegarla en manuscrito/manuscrito.tex.

Uso: python tablas_p7.py

Lee campana/resultados/v5.json y c0_c1.json (resultados de P6, con hash registrado en la bitácora). El manuscrito
es un único archivo .tex: este script no escribe archivos LaTeX; imprime el bloque para pegarlo y sirve para
verificar que los números del manuscrito coinciden con los resultados.
"""
import json
from pathlib import Path

RES = Path(__file__).resolve().parent.parent / "campana" / "resultados"


def f(x, d=2):
    x = round(x, d) + 0.0          # evita "-0.00"
    return f"{x:.{d}f}".replace("-", "$-$")


def main():
    v5 = json.loads((RES / "v5.json").read_text(encoding="utf-8"))
    cc = json.loads((RES / "c0_c1.json").read_text(encoding="utf-8"))
    filas = []
    for g in "BC":
        corr = cc["grupos"][g]["corridas"]
        corr5 = v5["grupos"][g]["corridas"]
        for k, (nombre, c) in enumerate(corr.items(), start=1):
            fit = corr5[nombre]["fit_H"]
            s = corr5[nombre]["s_T4"]
            filas.append(f"{g} & {k} & {f(c['suave']['rmse_H'])} & {f(c['prbs']['rmse_H'])} & {f(c['fopdt']['rmse_H'])} & "
                         f"{f(c['persistencia']['rmse_H'])} & {f(s)} & {100 * fit:.1f} & {f(c['suave']['error_medio'])} & "
                         f"{f(c['prbs']['error_medio'])} \\\\")
        c0, c1 = cc["grupos"][g]["C0"], cc["grupos"][g]["C1"]
        filas.append(f"\\multicolumn{{2}}{{l}}{{Mean {g}}} & {f(c0['R_a'])} & {f(c0['R_b'])} & {f(c1['R_b'])} & "
                     f"{f(v5['grupos'][g]['R_pers'])} & -- & {100 * v5['grupos'][g]['FIT_H']:.1f} & "
                     f"{f(c0['e_medio_a'])} & {f(c0['e_medio_b'])} \\\\")
        if g == "B":
            filas.append("\\midrule")
    print("% --- T3 generada por campana/tablas_p7.py (no editar a mano) ---")
    print("\n".join(filas))


if __name__ == "__main__":
    main()
