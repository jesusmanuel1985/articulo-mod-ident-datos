"""Tablas del F-set de P7 impresas como LaTeX para pegarlas en manuscrito/manuscrito.tex.

Uso: python tablas_p7.py            # T3 (RMSE_H por réplica)
     python tablas_p7.py --supl     # S-T1 (K diarias, desde la bitácora) y S-T2 (parámetros, desde estimacion.json)

Lee campana/resultados/v5.json y c0_c1.json (resultados de P6, con hash registrado en la bitácora). El manuscrito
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
    print("% --- T3 generada por campana/tablas_p7.py (no editar a mano) ---")
    print("\n".join(filas))


def k_diarias():
    """S-T1: diferencia transmisor − DIN (%) de K r3–r11, leída de las tablas de la bitácora."""
    txt = (RAIZ / "datos_campana" / "bitacora_campana.md").read_text(encoding="utf-8")
    bloques = re.split(r"\n### ", txt)
    filas = []
    for b in bloques:
        m = re.match(r"K réplica (\d+) \((\d\d:\d\d), P5 (v[\d.]+)", b)
        if not m:
            continue
        dif = {}
        for etapa in ("Sola", "Las 4"):
            mm = re.search(rf"\| {etapa}: diferencia \| (.+?) \|\n", b)
            dif[etapa] = [x.strip().replace("*", "").replace(" %", "").replace("−", "-").replace("+", "")
                          for x in mm.group(1).split("|")]
        cumple = "Met" if all(abs(float(x)) <= 5 for e in dif.values() for x in e) else "Not met"
        cel = " & ".join(f(float(x), 1) for x in dif["Sola"] + dif["Las 4"])
        filas.append(f"r{m.group(1)} & {m.group(3)} & {cel} & {cumple} \\\\")
    print("% --- S-T1 generada por campana/tablas_p7.py --supl (no editar a mano) ---")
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
    print(f"% retardo d: suave {m['bilineal_suave']['retardo_s']} s, PRBS {m['bilineal_prbs']['retardo_s']} s; "
          f"h_i en cota 0: suave {m['bilineal_suave']['en_cota']}, PRBS {m['bilineal_prbs']['en_cota']}")
    fo = m["fopdt_prbs"]
    print("% --- S-T2 (FOPDT) ---")
    for c in ("caudal", "Q1", "Q2", "Q3", "Q4"):
        k = fo["parametros"]["K_caudal_C_por_L_h" if c == "caudal" else f"K_{c}_C_por_kW"]
        print(f"{c} & {k:.4f} & {fo['parametros'][f'tau_{c}_s']:.0f} & {fo['retardos_s'][c]:.1f} \\\\")
    print(f"% punto de operación IP: {fo['punto_operacion_IP']}")


if __name__ == "__main__":
    if "--supl" in sys.argv:
        k_diarias()
        parametros()
    else:
        main()
