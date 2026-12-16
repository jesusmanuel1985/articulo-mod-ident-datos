"""Tablas del F-set de P7 impresas como LaTeX para pegarlas en manuscrito/Paper_Loreto_Baima.tex.

Uso: python tablas_p7.py            # T3 (RMSE_H por réplica)
     python tablas_p7.py --supl     # S-T1 (K diarias, desde los crudos y k_lecturas_din.csv) y S-T2 (estimacion.json)

Lee campana/resultados/v5.json, c0_c1.json y extension.json (resultados de P6 y de la evaluación única de la
extensión, con hash registrado en la bitácora). El manuscrito
es un único archivo .tex: este script no escribe archivos LaTeX; imprime el bloque para pegarlo y sirve para
verificar que los números del manuscrito coinciden con los resultados.
"""
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
RES = RAIZ / "campana" / "resultados"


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
    ext = RES / "extension.json"
    if ext.exists():                           # bloque de la extensión P5-X (evaluación única del 2026-12-16)
        x = json.loads(ext.read_text(encoding="utf-8"))
        pm = x["por_mascara"]
        filas.append("\\midrule")
        filas.append("\\multicolumn{10}{l}{\\textit{Extension, one run per mask}} \\\\")
        for k in sorted(pm):
            c = pm[k]
            filas.append(f"{k} & -- & {f(c['R_s'])} & {f(c['R_p'])} & {f(c['R_fopdt'])} & {f(c['R_pers'])} & "
                         f"{f(c['s_T4'])} & {100 * c['FIT_H']:.1f} & {f(c['e_medio_suave'])} & {f(c['e_medio_prbs'])} \\\\")
        media = lambda c: sum(v[c] for v in pm.values()) / len(pm)
        filas.append(f"\\multicolumn{{2}}{{l}}{{Mean D--L}} & {f(media('R_s'))} & {f(media('R_p'))} & "
                     f"{f(media('R_fopdt'))} & {f(media('R_pers'))} & -- & {100 * media('FIT_H'):.1f} & "
                     f"{f(media('e_medio_suave'))} & {f(media('e_medio_prbs'))} \\\\")
    print("% --- T3 generada por campana/tablas_p7.py (no editar a mano) ---")
    print("\n".join(filas))


S_CAL = (37.31, 42.88, 38.75, 37.87)        # calibración de corriente del 27-11 (cuentas/A)
N0_CAL = (5.05, 4.15, 4.22, 4.05)           # cuentas a corriente nula


def corriente_transmisor(ruta):
    """Media de la corriente del transmisor desde los 25 s de cada etapa de K (protocolo de 690 s)."""
    import csv as _csv
    filas = [r for r in _csv.DictReader(open(ruta, encoding="utf-8")) if r["fase"] == "ensayo"]
    t = [float(r["t_corrida (s)"]) for r in filas]
    I = [[(float(r[f"Current sensor {k}"]) / 0.02 - N0_CAL[k - 1]) / S_CAL[k - 1] for k in range(1, 5)] for r in filas]
    media = lambda idx, k: sum(I[i][k] for i in idx) / len(idx)
    sola = [media([i for i, x in enumerate(t) if 60 + 120 * k + 25 <= x < 120 + 120 * k], k) for k in range(4)]
    idx4 = [i for i, x in enumerate(t) if 565 <= x < 630]
    return {"sola": sola, "las4": [media(idx4, k) for k in range(4)]}


def k_diarias():
    """S-T1: diferencia transmisor − DIN (%) de K r3–r14 (r12–r14: extensión P5-X), desde los CSV crudos y datos_campana/k_lecturas_din.csv."""
    import csv as _csv
    din = {}
    for r in _csv.DictReader(open(RAIZ / "datos_campana" / "k_lecturas_din.csv", encoding="utf-8")):
        din[(int(r["replica"]), r["etapa"], int(r["resistencia"]))] = float(r["A"])
    crudos = RAIZ / "datos_campana" / "crudos"
    filas = []
    for n in range(3, 15):
        ruta = next(crudos.glob(f"P5*_K_r{n}_run_18_*_part_1.csv"))
        version = ruta.name.split("_")[0][2:]
        tr = corriente_transmisor(ruta)
        dif = [100 * (tr[e][k] / din[(n, e, k + 1)] - 1) for e in ("sola", "las4") for k in range(4)]
        cumple = "Met" if all(abs(round(x, 1)) <= 5 for x in dif) else "Not met"
        filas.append(f"r{n} & {version} & " + " & ".join(f(x, 1) for x in dif) + f" & {cumple} \\\\")
    print("% --- S-T1 generada por campana/tablas_p7.py --supl desde los crudos (no editar a mano) ---")
    print("\n".join(filas))


def parametros():
    """S-T2: parámetros de los modelos congelados con IC 95 % bootstrap."""
    m = json.loads((RAIZ / "campana" / "modelos" / "estimacion.json").read_text(encoding="utf-8"))
    print("% --- S-T2 (bilineales) generada por campana/tablas_p7.py --supl ---")
    for i in range(1, 5):
        cel = []
        for clave in ("bilineal_suave", "bilineal_prbs"):
            b = m[clave]
            for nom, d in ((f"C{i}_kJ_K", 1), (f"g{i}", 2)):
                v, (lo, hi) = b["parametros"][nom], b["bootstrap"]["ic95"][nom]
                cel.append(f"{v:.{d}f} [{lo:.{d}f}, {hi:.{d}f}]")
        print(f"{i} & " + " & ".join(cel) + " \\\\")
    print(f"% retardo θ: suave {m['bilineal_suave']['retardo_s']} s, PRBS {m['bilineal_prbs']['retardo_s']} s; "
          f"h_i en cota 0: suave {m['bilineal_suave']['en_cota']}, PRBS {m['bilineal_prbs']['en_cota']}")
    fo = m["fopdt_prbs"]
    print("% --- S-T2 (FOPDT) ---")
    for c in ("caudal", "Q1", "Q2", "Q3", "Q4"):
        k = fo["parametros"]["K_caudal_C_por_L_h" if c == "caudal" else f"K_{c}_C_por_kW"]
        dec = 4 if c == "caudal" else 2              # caudal: 3 cifras significativas; potencias: 2 decimales, como en el texto
        print(f"{c} & {k:.{dec}f} & {fo['parametros'][f'tau_{c}_s']:.0f} & {fo['retardos_s'][c]:.1f} \\\\")
    print(f"% punto de operación IP: {fo['punto_operacion_IP']}")


if __name__ == "__main__":
    if "--supl" in sys.argv:
        k_diarias()
        parametros()
    else:
        main()
