"""Figuras F1–F6 del F-set de P7 (Estudio 1), a ancho de una columna (8.5 cm) cuando es posible.

Uso: python figuras_p7.py               # F1–F6 (Estudio 1)
     python figuras_p7.py --extension   # F7–F8 (extensión P5-X, desde campana/resultados/extension.json) y FS1 (máscaras D–L)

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
# Barras legibles en escala de grises: tono más trama (comentario del autor, 2026-12-09)
BARRA = {"prbs": dict(color="k", hatch=""), "suave": dict(color="r", hatch="////"),
         "fopdt": dict(color="b", hatch="...."), "persistencia": dict(color="0.6", hatch="xxx")}
plt.rcParams["hatch.linewidth"] = 0.35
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


# ------------------------------------------------------------------ F1: señales (rehecha en v1.4b: paneles separados y máscaras por colector)
def tramos_on(t, e):
    out, ini = [], None
    for i in range(len(t)):
        if e[i] == 1 and ini is None:
            ini = t[i]
        if (e[i] == 0 or i == len(t) - 1) and ini is not None:
            out.append((ini, t[i] - ini))
            ini = None
    return out


def f1():
    fig, axes = plt.subplots(6, 1, figsize=(W1, 13.5 * CM), sharex=True,
                             gridspec_kw={"height_ratios": [1, 1, 1, 0.8, 0.8, 0.8]})
    s_ = leer(SEN / "comando_IS.csv")
    tasa = np.max(np.abs(np.diff(s_[:, 1]) / np.diff(s_[:, 0])))
    for ax, archivo, txt, lab in ((axes[0], "comando_IP.csv", "PRBS identification command", "(a)"),
                                  (axes[1], "comando_IS.csv", f"Smooth identification command, at most {tasa:.1f} L/h per second", "(b)"),
                                  (axes[2], "comando_V.csv", "Validation command (recorded PI sequence)", "(c)")):
        c = leer(SEN / archivo)
        ax.plot(c[:, 0], c[:, 1], color="k", linewidth=0.8)
        for y in (200, 400):
            ax.axhline(y, color="0.6", linestyle="--", linewidth=0.6)
        ax.set_ylim(150, 470)
        ax.set_yticks([200, 300, 400])
        ax.set_ylabel("L/h")
        ax.text(0.01, 0.97, txt, transform=ax.transAxes, ha="left", va="top", fontsize=7,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.5))
        letra(ax, lab)
    print(f"F1: tasa máx. del comando IS {tasa:.2f} L/h·s; rango IS {s_[:, 1].min():.0f}–{s_[:, 1].max():.0f} L/h")
    for ax, k, lab in zip(axes[3:], "ABC", ("(d)", "(e)", "(f)")):
        m = leer(SEN / f"mascara_{k}.csv")
        for p in range(1, 5):
            ax.broken_barh(tramos_on(m[:, 0], m[:, p]), (4 - p + 0.32, 0.36), facecolors="k", linewidth=0)
        ax.set_yticks([3.5, 2.5, 1.5, 0.5])
        ax.set_yticklabels(["Coll. 1", "Coll. 2", "Coll. 3", "Coll. 4"], fontsize=6.5)
        ax.tick_params(axis="y", length=0)
        ax.set_ylim(0, 4)
        uso = {"A": "identification", "B": "validation", "C": "validation"}[k]
        ax.set_ylabel(f"Mask {k}", fontsize=8)
        ax.text(1.0, 1.02, f"heater on, mask {k} ({uso})", transform=ax.transAxes, ha="right", va="bottom", fontsize=6.5)
        letra(ax, lab)
        tt = np.arange(0, 6000, 1.0)
        n = np.array([m[np.searchsorted(m[:, 0], x, side="right") - 1, 1:5].sum() for x in tt])
        print(f"F1: máscara {k}: fracción con las 4 encendidas {np.mean(n == 4):.2f}, media encendidas {n.mean():.2f}")
    axes[-1].set_xlim(0, 6000)
    axes[-1].set_xlabel("time (s)")
    fig.align_ylabels(axes)
    fig.tight_layout(h_pad=0.5)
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
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(W1, 9.5 * CM), gridspec_kw={"height_ratios": [1.6, 0.8]})
    ax.errorbar(q, kb, yerr=2 * u, fmt="o", color="k", markersize=4, capsize=2, elinewidth=0.8)
    qq = np.linspace(190, 410, 50)
    ax.plot(qq, K[400][0] * 400 / qq, color="0.4", linestyle=":", linewidth=0.9,
            label="inversely proportional to flow rate")
    ax.set_xlim(180, 420)
    ax.set_xticks([200, 300, 400])
    ax.set_ylim(0, 4.8)
    ax.set_xlabel("Flow rate (L/h)")
    ax.set_ylabel(r"Static gain $G$ (°C/kW)")
    ax.legend(loc="upper right", handlelength=1.8)
    letra(ax, "(a)")
    ax2.errorbar([R], [0], xerr=[[U], [U]], fmt="s", color="k", markersize=4, capsize=2.5, elinewidth=0.9)
    for x, ls, lab in ((1.0, "-.", "linear model,\nratio 1"), (1.5, "--", "threshold,\n1.5"),
                       (2.0, ":", "balance without\nlosses, ratio 2")):
        ax2.axvline(x, color="k", linestyle=ls, linewidth=0.8)
        ax2.text(x, 1.03, lab, fontsize=6.5, ha="center", va="bottom", transform=ax2.get_xaxis_transform())
    ax2.set_ylim(-0.6, 0.6)
    ax2.set_yticks([])
    ax2.set_xlim(0.8, 2.3)
    ax2.set_xlabel(r"Gain ratio $G(200)/G(400)$")
    ax2.text(-0.02, 1.25, "(b)", transform=ax2.transAxes, ha="right", va="bottom", fontweight="bold")
    fig.tight_layout(h_pad=2.2)
    guardar(fig, "F2_no_linealidad")


# ------------------------------------------------------------------ F3–F4: C1, E4, C0
def por_mascara(res, modelo):
    return {g: np.array([c[modelo]["rmse_H"] for c in res["grupos"][g]["corridas"].values()]) for g in "BC"}


def bosque(ax, valores, centros, u, margen, etiquetas, xlim, xlabel):
    """Diferencia por máscara ± u_comb, réplicas como puntos; líneas en 0 y en el margen.
    El desenlace va en la etiqueta del eje y, para no cruzar las líneas verticales."""
    for i, g in enumerate("BC"):
        y = 1 - i
        ax.errorbar(centros[g], y, xerr=u[g], fmt="s", color="k", markersize=4, capsize=2.5, elinewidth=1.0, zorder=3)
        ax.plot(valores[g], np.full(3, y - 0.22), **REPLICA)
    ax.axvline(0, color="0.5", linewidth=0.8)
    if margen is not None:
        ax.axvline(margen, color="k", linestyle="--", linewidth=0.9)
    ax.set_yticks([1, 0])
    ax.set_yticklabels([etiquetas["B"], etiquetas["C"]], fontsize=7.5)
    ax.set_ylim(-0.55, 1.4)
    ax.set_xlim(*xlim)
    ax.set_xlabel(xlabel)


def barras(ax, res, modelos, umbral=None):
    datos = {m: por_mascara(res, m) for m in modelos}
    ancho = 0.8 / len(modelos)
    for j, m in enumerate(modelos):
        for i, g in enumerate("BC"):
            x = i + (j - (len(modelos) - 1) / 2) * ancho
            v = datos[m][g]
            ax.bar(x, v.mean(), ancho * 0.9, color=BARRA[m]["color"], alpha=0.75, hatch=BARRA[m]["hatch"],
                   edgecolor="k", linewidth=0.5, yerr=v.std(ddof=1), capsize=2,
                   error_kw={"linewidth": 0.8, "alpha": 1}, label=NOMBRE[m] if i == 0 else None)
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
           {g: c1[g]["u_comb"] for g in "BC"}, None, {g: f"Mask {g}\nsupported" for g in "BC"}, (-0.95, 0.15),
           r"$\bar d_1$ = RMSE$_H$(bilinear) − RMSE$_H$(FOPDT) (°C)")
    letra(ax2, "(b)")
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
        ax.plot([i - 0.42, i + 0.42], [c0[g]["M"]] * 2, color="k", linestyle="--", linewidth=0.9,
                label=r"Margin $M$" if i == 0 else None)
    ax.set_ylim(0, 1.45)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, handlelength=1)
    letra(ax, "(a)", dentro=True)
    etiq = {g: ("supported" if c0[g]["desenlace"] == "sostenido" else "inconclusive") for g in "BC"}
    bosque(ax2, {g: np.array(c0[g]["d_j"]) for g in "BC"}, {g: c0[g]["d_media"] for g in "BC"},
           {g: c0[g]["u_comb"] for g in "BC"}, c0["B"]["m"],
           {g: f"Mask {g}\n{etiq[g]}" for g in "BC"}, (0.0, 0.75),
           r"$\bar d$ = RMSE$_H$(smooth) − RMSE$_H$(PRBS) (°C)")
    ax2.text(c0["B"]["m"], -0.5, r" $m$ = 0.5 °C", color="k", fontsize=7, va="bottom")
    # Regla de H1 ilustrada (17-12, pedido del autor): zona sombreada dentro del margen, sin intervalos de
    # ejemplo (parecerían resultados). Barra entera dentro: sostenido; cruza m: no concluyente; entera fuera: refutado.
    m = c0["B"]["m"]
    x0, x1 = ax2.get_xlim()
    ax2.axvspan(x0, m, color="0.9", zorder=0, linewidth=0)
    ax2.text(0.02, 1.33, "within\nmargin", ha="left", va="top", fontsize=6.5, color="0.35", style="italic")
    ax2.text(x1 - 0.01, 1.33, "beyond\nmargin", ha="right", va="top", fontsize=6.5, color="0.35", style="italic")
    letra(ax2, "(b)")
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
        ax.plot(d["t"], d["T"][:, 3], color="0.75", linewidth=2.2, label="Measured $T_4$")
        for nombre, col, ls in (("prbs", "k", "-"), ("suave", "r", (0, (5, 1.5)))):
            pr, kd = bil[nombre]
            pred = np.array([em.simular_bil(pr, d, kd, i, i + cc.H + 1)[-1, 3] for i in ts])
            ax.plot(tH, pred, color=col, linewidth=0.9, linestyle=ls, label=NOMBRE[nombre])
        y = cc.simular_fopdt_desde(p, em.entradas_fopdt(d), uop, kds, cc.U_REPOSO)
        ax.plot(tH, d["T"][ts, 3] + y[ts + cc.H] - y[ts], color="b", linewidth=1.0, linestyle=(0, (1, 1)), label=NOMBRE["fopdt"])
        ax.axvline(tH[0], color="0.5", linewidth=0.6, linestyle=(0, (1, 1.5)))
        ax.set_ylabel(r"$T_4$ (°C)")
        ax.text(0.98, 0.04, f"mask {g}, replicate {j + 1}", transform=ax.transAxes, ha="right", fontsize=7)
        letra(ax, lab, dentro=True)
        print(f"F6 {g}: réplica {j + 1} ({nombres[j][:16]}), d_j {c0['d_j'][j]:.3f} frente a d̄ {c0['d_media']:.3f}")
    axes[0].legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, handlelength=1.5)
    axes[1].set_xlabel("time (s)")
    axes[1].set_xlim(0, 6000)
    fig.tight_layout(h_pad=0.4)
    guardar(fig, "F6_series")


# ------------------------------------------------------------------ F7 y F8: extensión P5-X (evaluación única del 2026-12-16)
def extension():
    return json.loads((RES / "extension.json").read_text(encoding="utf-8"))


def bosque_ext(ax, x, valores, regla, etiqueta, xlim, xlabel):
    """Un punto por máscara y, abajo, la media con sus límites unilaterales al 95 % (ē ± t·u_comb); línea en 0."""
    k = sorted(valores)
    ys = np.arange(len(k), 0, -1)
    ax.plot([valores[m] for m in k], ys, **REPLICA)
    ax.errorbar(regla["media"], 0, xerr=[[regla["media"] - regla["limite_inferior"]],
                                         [regla["limite_superior"] - regla["media"]]],
                fmt="s", color="k", markersize=4, capsize=2.5, elinewidth=1.0, zorder=3)
    ax.axvline(0, color="0.5", linewidth=0.8)
    ax.axhline(0.5, color="0.8", linewidth=0.5)
    ax.set_yticks(list(ys) + [0])
    ax.set_yticklabels([f"Mask {m}" for m in k] + [f"Mean\n{etiqueta}"], fontsize=7.5)
    ax.set_ylim(-0.7, len(k) + 0.6)
    ax.set_xlim(*xlim)
    ax.set_xlabel(xlabel)


def f7():
    x = extension()
    pm, h, a = x["por_mascara"], x["H1x"], x["A1x"]
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(W1, 12 * CM))
    trad = {"sostenido": "supported", "no concluyente": "inconclusive", "refutado": "refuted"}
    # Orden de los paneles (17-12, pedido del autor): (a) A1x, la premisa, y (b) H1x, como en el texto.
    bosque_ext(ax, x, {k: v["d1"] for k, v in pm.items()}, a, f"A1x {trad[a['desenlace']]}", (-0.95, 0.05),
               r"$d_{1,k}$ (°C)")
    letra(ax, "(a)")
    bosque_ext(ax2, x, {k: v["e"] for k, v in pm.items()}, h, f"H1x {trad[h['desenlace']]}", (-0.75, 0.25),
               r"$e_k = d_k - m_k$ (°C)")
    letra(ax2, "(b)")
    # Zonas de la regla (17-12, pedido del autor), con el mismo estilo de la Fig. 8b: sombreado a la izquierda del cero.
    for eje, izq, der in [(ax, "bilinear\nbetter", None), (ax2, "within\nmargin", "beyond\nmargin")]:
        x0, x1 = eje.get_xlim()
        y0, y1 = eje.get_ylim()
        eje.set_ylim(y0, y1 + 0.9)
        eje.axvspan(x0, 0, color="0.9", zorder=0, linewidth=0)
        eje.text(x0 + 0.02, y1 + 0.8, izq, ha="left", va="top", fontsize=6.5, color="0.35", style="italic")
        if der:
            eje.text(x1 - 0.01, y1 + 0.8, der, ha="right", va="top", fontsize=6.5, color="0.35", style="italic")
    fig.tight_layout(h_pad=0.8)
    print(f"F7 H1x: ē {h['media']:.3f} [{h['limite_inferior']:.3f}, {h['limite_superior']:.3f}] → {h['desenlace']}")
    print(f"F7 A1x: d̄1 {a['media']:.3f} [{a['limite_inferior']:.3f}, {a['limite_superior']:.3f}] → {a['desenlace']}")
    guardar(fig, "F7_extension")


def f8():
    x = extension()
    pm, e3 = x["por_mascara"], x["E3x"]
    fig, ax = plt.subplots(figsize=(W1, 6 * CM))
    for k in sorted(pm):
        fx, ey = 100 * pm[k]["frac4"], pm[k]["e"]
        ax.plot(fx, ey, **REPLICA)
        ax.annotate(k, (fx, ey), xytext=(3, 3), textcoords="offset points", fontsize=7)
    ax.axhline(0, color="0.5", linewidth=0.8)
    lo, hi = e3["ic95_bootstrap"]
    ax.text(0.02, 0.96, f"Spearman ρ = {num(e3['spearman'])}\n95 % interval [{num(lo)}, {num(hi)}]",
            transform=ax.transAxes, ha="left", va="top", fontsize=7.5)
    ax.set_xlabel("Time with the four heaters on (%)")
    ax.set_ylabel(r"$e_k$ (°C)")
    ax.set_xlim(-0.5, 10)
    ax.set_ylim(-0.75, 0.3)
    fig.tight_layout()
    print(f"F8 E3x: ρ {e3['spearman']:.2f} [{lo:.2f}, {hi:.2f}]")
    guardar(fig, "F8_E3x")


def fs1():
    """Figura suplementaria S1: las 8 máscaras de la extensión, con los tramos en que las cuatro están encendidas."""
    letras = "DEFGHIJL"
    fig, axes = plt.subplots(len(letras), 1, figsize=(W1, 17 * CM), sharex=True)
    tt = np.arange(0, 6000, 1.0)
    for ax, k in zip(axes, letras):
        m = leer(SEN / f"mascara_{k}.csv")
        n = np.array([m[np.searchsorted(m[:, 0], x, side="right") - 1, 1:5].sum() for x in tt])
        ax.broken_barh(tramos_on(tt, (n == 4).astype(int)), (0, 4), facecolors="0.85", linewidth=0)
        for p in range(1, 5):
            ax.broken_barh(tramos_on(m[:, 0], m[:, p]), (4 - p + 0.32, 0.36), facecolors="k", linewidth=0)
        ax.set_yticks([3.5, 2.5, 1.5, 0.5])
        ax.set_yticklabels(["Coll. 1", "Coll. 2", "Coll. 3", "Coll. 4"], fontsize=6)
        ax.tick_params(axis="y", length=0)
        ax.set_ylim(0, 4)
        ax.set_ylabel(f"Mask {k}", fontsize=8)
        ax.text(1.0, 1.02, f"four heaters on {100 * np.mean(n == 4):.1f} % of the run", transform=ax.transAxes,
                ha="right", va="bottom", fontsize=6.5)
        print(f"FS1: máscara {k}: fracción con las 4 encendidas {100 * np.mean(n == 4):.1f} %")
    axes[-1].set_xlim(0, 6000)
    axes[-1].set_xlabel("time (s)")
    fig.align_ylabels(axes)
    fig.tight_layout(h_pad=0.35)
    guardar(fig, "FS1_mascaras_extension")


if __name__ == "__main__" and "--extension" in sys.argv:
    f7()
    f8()
    fs1()
elif __name__ == "__main__":
    f1()
    f2()
    f3()
    f4()
    f5()
    f6()
