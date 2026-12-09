"""Figuras F1–F6 del F-set de P7 (Estudio 1), a ancho de una columna (8.5 cm) cuando es posible.

Uso: python figuras_p7.py

Lee solo resultados de P6 y archivos de señales (con hash registrado): campana/senales/, campana/resultados/
(v5.json, c0_c1.json, c3.json) y los CSV de NL en datos_campana/crudos/ (K_b con analisis_bloque_nl.py, sin
cambios). Escribe figuras/F1…F5.{pdf,png} e imprime los valores graficados para contrastarlos con la bitácora.
Estilo del artículo anterior del autor (paper-banco-prueba2026/Figures): Times New Roman, ejes en caja,
negro/gris/rojo/azul, réplicas como círculos blancos, leyendas sin marco, 600 dpi.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
SEN = RAIZ / "campana" / "senales"
RES = RAIZ / "campana" / "resultados"
CRUDOS = RAIZ / "datos_campana" / "crudos"
SALIDA = RAIZ / "figuras"
SALIDA.mkdir(exist_ok=True)

CM = 1 / 2.54
W1 = 8.5 * CM                       # una columna
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 9, "mathtext.fontset": "stix",
                     "axes.linewidth": 0.8, "xtick.direction": "out", "ytick.direction": "out",
                     "legend.frameon": False, "legend.fontsize": 8})
COL = {"suave": "r", "prbs": "k", "fopdt": "b", "persistencia": "0.6"}
NOMBRE = {"suave": "Bilinear, smooth", "prbs": "Bilinear, PRBS", "fopdt": "FOPDT, PRBS", "persistencia": "Persistence"}
REPLICA = dict(marker="o", markersize=3, markerfacecolor="white", markeredgecolor="k", markeredgewidth=0.6,
               linestyle="none", zorder=4)


def guardar(fig, nombre):
    for ext in ("pdf", "png"):
        fig.savefig(SALIDA / f"{nombre}.{ext}", dpi=600, bbox_inches="tight", pad_inches=0.02,
                    metadata={"CreationDate": None} if ext == "pdf" else None)   # PDF reproducible
    plt.close(fig)
    print(f"  -> figuras/{nombre}.pdf")


def letra(ax, s, dentro=False):
    if dentro:
        ax.text(0.02, 0.97, s, transform=ax.transAxes, ha="left", va="top", fontweight="bold")
    else:
        ax.text(-0.02, 1.02, s, transform=ax.transAxes, ha="right", va="bottom", fontweight="bold")


def num(x, d=2):
    return f"{x:.{d}f}".replace("-", "−")


def leer(ruta):
    return np.loadtxt(ruta, delimiter=",", skiprows=1)


# ------------------------------------------------------------------ F1: señales
def f1():
    fig, axes = plt.subplots(3, 1, figsize=(W1, 11 * CM), gridspec_kw={"height_ratios": [1.2, 1.0, 1.3]})
    ax = axes[0]
    for rama, col, lab in (("IP", "k", "PRBS (IP)"), ("IS", "r", "Smooth (IS)")):
        c = leer(SEN / f"comando_{rama}.csv")
        ax.plot(c[:, 0], c[:, 1], color=col, linewidth=0.8, label=lab)
    s = leer(SEN / "comando_IS.csv")
    tasa = np.max(np.abs(np.diff(s[:, 1]) / np.diff(s[:, 0])))
    for y in (200, 400):
        ax.axhline(y, color="0.5", linestyle="--", linewidth=0.6)
    ax.set_ylim(150, 470)
    ax.set_ylabel("Command (L/h)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.22), ncol=2, handlelength=1.5)
    ax.text(0.99, 0.04, f"smooth: max. rate {tasa:.1f} L/(h s) (limit 2)", transform=ax.transAxes,
            ha="right", va="bottom", fontsize=7)
    letra(ax, "(a)")
    print(f"F1a: tasa máx. del comando IS {tasa:.2f} L/h·s; rango IS {s[:, 1].min():.0f}–{s[:, 1].max():.0f} L/h")

    ax = axes[1]
    v = leer(SEN / "comando_V.csv")
    ax.plot(v[:, 0], v[:, 1], color="k", linewidth=0.8)
    for y in (200, 400):
        ax.axhline(y, color="0.5", linestyle="--", linewidth=0.6)
    ax.set_ylim(150, 470)
    ax.set_ylabel("Command (L/h)")
    ax.text(0.01, 0.04, "validation (recorded PI sequence)", transform=ax.transAxes, fontsize=7)
    letra(ax, "(b)")
    print(f"F1b: comando de validación {v[:, 1].min():.0f}–{v[:, 1].max():.0f} L/h")

    ax = axes[2]
    y0 = 0
    ticks, etiquetas = [], []
    for k in "CBA":
        m = leer(SEN / f"mascara_{k}.csv")
        for p in range(4, 0, -1):
            t, e = m[:, 0], m[:, p]
            ini = None
            tramos = []
            for i in range(len(t)):
                if e[i] == 1 and ini is None:
                    ini = t[i]
                if (e[i] == 0 or i == len(t) - 1) and ini is not None:
                    tramos.append((ini, t[i] - ini))
                    ini = None
            ax.broken_barh(tramos, (y0, 0.8), facecolors={"A": "0.45", "B": "k", "C": "r"}[k], linewidth=0)
            ticks.append(y0 + 0.4)
            etiquetas.append(f"{k}{p}")
            y0 += 1
        y0 += 0.6
        tt = np.arange(0, 6000, 1.0)
        n = np.array([m[np.searchsorted(m[:, 0], x, side="right") - 1, 1:5].sum() for x in tt])
        print(f"F1c: máscara {k}: fracción con las 4 encendidas {np.mean(n == 4):.2f}, media encendidas {n.mean():.2f}")
    ax.set_yticks(ticks)
    ax.set_yticklabels(etiquetas, fontsize=6.5)
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(-0.3, y0 - 0.3)
    for a in axes:
        a.set_xlim(0, 6000)
    axes[0].set_xticklabels([])
    axes[1].set_xticklabels([])
    ax.set_xlabel("time (s)")
    ax.set_ylabel("Mask, heater")
    letra(ax, "(c)")
    fig.align_ylabels(axes)
    guardar(fig, "F1_senales")


# ------------------------------------------------------------------ F2: C7
def k_nl():
    script = RAIZ / "campana" / "analisis_bloque_nl.py"
    out = {}
    for q, nombre in ((200, "NL200_r1_run_18_Test_taken_at_2026-12-02_08-04-08"),
                      (300, "NL300_r1_run_18_Test_taken_at_2026-12-02_10-20-19"),
                      (400, "NL400_r1_run_18_Test_taken_at_2026-12-02_09-11-22")):
        txt = subprocess.run([sys.executable, str(script), str(CRUDOS / f"P5v1.7_{nombre}_part_1.csv")],
                             capture_output=True, text=True, check=True).stdout
        mk = re.search(r"K_b ([\d.]+) °C/kW .* u\(K\) ([\d.]+)", txt)
        out[q] = (float(mk.group(1)), float(mk.group(2)))
    return out


def f2():
    K = k_nl()
    q = np.array(sorted(K))
    kb = np.array([K[x][0] for x in q])
    u = np.array([K[x][1] for x in q])
    R = K[200][0] / K[400][0]
    uR = R * np.hypot(K[200][1] / K[200][0], K[400][1] / K[400][0])
    U = 2 * uR
    print("F2: K_b ± u (°C/kW):", {int(a): (round(b, 3), round(c, 3)) for a, b, c in zip(q, kb, u)},
          f"R = {R:.3f}, u(R) = {uR:.3f}, U = {U:.3f}, intervalo [{R - U:.3f}, {R + U:.3f}]")
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(W1, 5.2 * CM), gridspec_kw={"width_ratios": [1.8, 1.2]})
    ax.errorbar(q, kb, yerr=2 * u, fmt="o", color="k", markersize=4, capsize=2, elinewidth=0.8)
    qq = np.linspace(190, 410, 50)
    ax.plot(qq, K[400][0] * 400 / qq, color="0.6", linestyle=":", linewidth=0.8, label=r"$\propto 1/\dot m$")
    ax.set_xlim(180, 420)
    ax.set_xticks([200, 300, 400])
    ax.set_ylim(0, 4.6)
    ax.set_xlabel("Flow rate (L/h)")
    ax.set_ylabel(r"Static gain $K$ (°C/kW)")
    ax.legend(loc="upper right", handlelength=1.5)
    letra(ax, "(a)")
    ax2.errorbar([-0.3], [R], yerr=[[U], [U]], fmt="s", color="k", markersize=4, capsize=2, elinewidth=0.8)
    for y, ls, lab in ((1.5, "--", "threshold 1.5"), (2.0, ":", "no losses, 2"), (1.0, "-.", "linear, 1")):
        ax2.axhline(y, color="r" if y == 1.5 else "0.5", linestyle=ls, linewidth=0.8)
        ax2.text(0.58, y + 0.02, lab, fontsize=6.5, va="bottom", ha="right")
    ax2.set_xlim(-0.6, 0.6)
    ax2.set_xticks([-0.3])
    ax2.set_xticklabels([r"$K_{200}/K_{400}$"])
    ax2.set_ylim(0.8, 2.4)
    ax2.set_ylabel("Gain ratio")
    letra(ax2, "(b)")
    fig.tight_layout(w_pad=0.8)
    guardar(fig, "F2_no_linealidad")


# ------------------------------------------------------------------ F3–F4: C1, E4, C0
def por_mascara(res, modelo):
    return {g: np.array([c[modelo]["rmse_H"] for c in res["grupos"][g]["corridas"].values()]) for g in "BC"}


def bosque(ax, valores, centros, u, margen, etiquetas, xlim, xlabel):
    """Diferencia por máscara ± u_comb, réplicas como puntos; líneas en 0 y en el margen."""
    for i, g in enumerate("BC"):
        y = 1 - i
        ax.errorbar(centros[g], y, xerr=u[g], fmt="s", color="k", markersize=4, capsize=2.5, elinewidth=1.0, zorder=3)
        ax.plot(valores[g], np.full(3, y - 0.18), **REPLICA)
        ax.text(xlim[0] + 0.02 * (xlim[1] - xlim[0]), y + 0.2, etiquetas[g], ha="left", va="bottom", fontsize=7)
    ax.axvline(0, color="0.5", linewidth=0.8)
    if margen is not None:
        ax.axvline(margen, color="r", linestyle="--", linewidth=0.9)
    ax.set_yticks([1, 0])
    ax.set_yticklabels(["Mask B", "Mask C"])
    ax.set_ylim(-0.6, 1.95)
    ax.set_xlim(*xlim)
    ax.set_xlabel(xlabel)


def barras(ax, res, modelos, umbral=None):
    datos = {m: por_mascara(res, m) for m in modelos}
    ancho = 0.8 / len(modelos)
    for j, m in enumerate(modelos):
        for i, g in enumerate("BC"):
            x = i + (j - (len(modelos) - 1) / 2) * ancho
            v = datos[m][g]
            ax.bar(x, v.mean(), ancho * 0.9, color=COL[m], alpha=0.75, yerr=v.std(ddof=1), capsize=2,
                   error_kw={"linewidth": 0.8}, label=NOMBRE[m] if i == 0 else None)
            ax.plot(np.full(3, x), v, **REPLICA)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Mask B", "Mask C"])
    ax.set_ylabel(r"RMSE$_H$ (°C)")
    return datos


def f3():
    v5 = json.loads((RES / "v5.json").read_text(encoding="utf-8"))
    cc = json.loads((RES / "c0_c1.json").read_text(encoding="utf-8"))
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(W1, 10 * CM), gridspec_kw={"height_ratios": [1.3, 1]})
    barras(ax, cc, ["prbs", "fopdt", "persistencia"])
    for i, g in enumerate("BC"):
        ax.text(i, 6.0, f"FIT$_H$ = {100 * v5['grupos'][g]['FIT_H']:.0f} %", ha="center", fontsize=7)
    ax.set_ylim(0, 6.6)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, handlelength=1)
    letra(ax, "(a)", dentro=True)
    c1 = {g: cc["grupos"][g]["C1"] for g in "BC"}
    bosque(ax2, {g: np.array(c1[g]["d_j"]) for g in "BC"}, {g: c1[g]["d_media"] for g in "BC"},
           {g: c1[g]["u_comb"] for g in "BC"}, None, {g: f"$\\bar d_1$ = {num(c1[g]['d_media'])} ± {num(c1[g]['u_comb'])} °C"
                                                     for g in "BC"}, (-0.95, 0.15),
           r"$\bar d_1$ = RMSE$_H$(bilinear) − RMSE$_H$(FOPDT) (°C)")
    letra(ax2, "(b)", dentro=True)
    fig.tight_layout(h_pad=0.6)
    for g in "BC":
        print(f"F3 {g}: R_p {v5['grupos'][g]['R_p']:.3f} R_pers {v5['grupos'][g]['R_pers']:.3f} FIT {100 * v5['grupos'][g]['FIT_H']:.1f} %;"
              f" R_fopdt {c1[g]['R_b']:.3f}; d1 {c1[g]['d_media']:.3f} ± {c1[g]['u_comb']:.3f}")
    guardar(fig, "F3_referencia_C1")


def f4():
    cc = json.loads((RES / "c0_c1.json").read_text(encoding="utf-8"))
    c0 = {g: cc["grupos"][g]["C0"] for g in "BC"}
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(W1, 10 * CM), gridspec_kw={"height_ratios": [1.2, 1]})
    barras(ax, cc, ["prbs", "suave"])
    for i, g in enumerate("BC"):
        ax.plot([i - 0.42, i + 0.42], [c0[g]["M"]] * 2, color="r", linestyle="--", linewidth=0.9,
                label=r"Margin $M$" if i == 0 else None)
    ax.set_ylim(0, 1.45)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, handlelength=1)
    letra(ax, "(a)", dentro=True)
    etiq = {g: ("supported" if c0[g]["desenlace"] == "sostenido" else "inconclusive (L3)") for g in "BC"}
    bosque(ax2, {g: np.array(c0[g]["d_j"]) for g in "BC"}, {g: c0[g]["d_media"] for g in "BC"},
           {g: c0[g]["u_comb"] for g in "BC"}, c0["B"]["m"],
           {g: f"{c0[g]['d_media']:.2f} ± {c0[g]['u_comb']:.2f} °C: {etiq[g]}" for g in "BC"}, (-0.05, 0.75),
           r"$\bar d$ = RMSE$_H$(smooth) − RMSE$_H$(PRBS) (°C)")
    ax2.text(c0["B"]["m"], -0.55, r" $m$ = 0.5 °C", color="r", fontsize=7, va="bottom")
    letra(ax2, "(b)", dentro=True)
    fig.tight_layout(h_pad=0.6)
    for g in "BC":
        print(f"F4 {g}: R_s {c0[g]['R_a']:.3f} R_p {c0[g]['R_b']:.3f} M {c0[g]['M']:.3f} d {c0[g]['d_media']:.3f}"
              f" ± {c0[g]['u_comb']:.3f} (m {c0[g]['m']:.3f}) → {c0[g]['desenlace']}")
    guardar(fig, "F4_C0")


# ------------------------------------------------------------------ F5: C3
def f5():
    c3 = json.loads((RES / "c3.json").read_text(encoding="utf-8"))
    fig, ax = plt.subplots(figsize=(W1, 5.5 * CM))
    for j, (rama, col, lab, mk) in enumerate((("prbs", "k", "PRBS", "o"), ("suave", "r", "Smooth", "s"))):
        for i in range(4):
            p = c3["parametros"][f"C{i + 1}_kJ_K"][rama]
            x = i + (j - 0.5) * 0.25
            ax.errorbar(x, p["estimado"], yerr=[[p["estimado"] - p["ic95"][0]], [p["ic95"][1] - p["estimado"]]],
                        fmt=mk, color=col, markersize=4, capsize=2, elinewidth=0.8, label=lab if i == 0 else None)
    ax.set_xticks(range(4))
    ax.set_xticklabels([f"$C_{i}$" for i in range(1, 5)])
    ax.set_ylabel("Heat capacity (kJ/K)")
    ax.set_ylim(0, 20)
    ax.legend(loc="upper right", ncol=2, handlelength=1)
    for k, v in c3["parametros"].items():
        print(f"F5 {k}: suave {v['suave']['estimado']:.2f} {np.round(v['suave']['ic95'], 2)}  "
              f"prbs {v['prbs']['estimado']:.2f} {np.round(v['prbs']['ic95'], 2)}  solapan {v['se_solapan']}")
    guardar(fig, "F5_C3")


# ------------------------------------------------------------------ F6: series de predicción (antes S-F1; RED a P7, F-set v1.2)
def f6():
    """Una réplica por máscara: la de d_j más cercano a d̄ de su máscara (regla fijada antes de graficar)."""
    sys.argv = [sys.argv[0]]                      # modo validación de evaluar_c0_c1 (sin --prueba)
    sys.path.insert(0, str(RAIZ / "campana"))
    import estimar_modelos as em
    import evaluar_c0_c1 as cc
    res = json.loads((RES / "c0_c1.json").read_text(encoding="utf-8"))
    bil, (p, kds, uop) = cc.modelos()
    fig, axes = plt.subplots(2, 1, figsize=(W1, 10 * CM), sharex=True)
    for ax, g, lab in zip(axes, "BC", ("(a)", "(b)")):
        c0 = res["grupos"][g]["C0"]
        nombres = list(res["grupos"][g]["corridas"])
        j = int(np.argmin(np.abs(np.array(c0["d_j"]) - c0["d_media"])))
        d = em.cargar(cc.v5.CRUDOS / nombres[j])
        ts = cc.instantes(d)
        tH = d["t"][ts + cc.H]
        ax.plot(d["t"], d["T"][:, 3], color="0.6", linewidth=1.6, label="Measured $T_4$")
        for nombre, col in (("prbs", "k"), ("suave", "r")):
            pr, kd = bil[nombre]
            pred = np.array([em.simular_bil(pr, d, kd, i, i + cc.H + 1)[-1, 3] for i in ts])
            ax.plot(tH, pred, color=col, linewidth=0.8, label=NOMBRE[nombre])
        y = cc.simular_fopdt_desde(p, em.entradas_fopdt(d), uop, kds, cc.U_REPOSO)
        ax.plot(tH, d["T"][ts, 3] + y[ts + cc.H] - y[ts], color="b", linewidth=0.8, linestyle="--", label=NOMBRE["fopdt"])
        ax.set_ylabel(r"$T_4$ (°C)")
        ax.text(0.98, 0.04, f"mask {g}, replicate {j + 1}", transform=ax.transAxes, ha="right", fontsize=7)
        letra(ax, lab, dentro=True)
        print(f"F6 {g}: réplica {j + 1} ({nombres[j][:16]}), d_j {c0['d_j'][j]:.3f} frente a d̄ {c0['d_media']:.3f}")
    axes[0].legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, handlelength=1.5)
    axes[1].set_xlabel("time (s)")
    axes[1].set_xlim(0, 6000)
    fig.tight_layout(h_pad=0.4)
    guardar(fig, "F6_series")


if __name__ == "__main__":
    f1()
    f2()
    f3()
    f4()
    f5()
    f6()
