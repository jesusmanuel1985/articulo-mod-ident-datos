"""Extensión P5-X v1.1 (P5_Extension_Diseno.md, congelada el 2026-12-10): H1x, V5x, A1x, E3x, E4x y sensibilidad.

Uso:
    python evaluar_extension.py --prueba   # prueba del código SOLO con las 6 corridas de validación del Estudio 1
    python evaluar_extension.py            # evaluación sobre las máscaras nuevas (se corre una sola vez)

Entrada (modo normal): datos_campana/extension_corridas_validas.json, con la corrida válida de cada máscara
({"D": "<archivo part_1>", ...}), escrito tras la clasificación de validez de cada corrida por el autor.
Salida: campana/resultados/extension[_prueba].json.

Fijado por P5-X v1.1 (§1, §5):
  - Por máscara k: RMSE_H de los tres modelos y de la persistencia, FIT_H del PRBS, d_k = RMSE_H(suave) − RMSE_H(PRBS),
    M_k = máx(1.5·R_p,k, R_p,k + 0.5 °C), m_k = M_k − R_p,k, e_k = d_k − m_k, d1_k = RMSE_H(PRBS) − RMSE_H(FOPDT),
    error medio de cada modelo. Los cálculos por corrida son los de evaluar_c0_c1.py y evaluar_v5.py, importados
    sin cambios (ventana, H, exclusiones, inicialización del FOPDT desde el reposo).
  - u_A = s/√n; u_B = |ē_s/R_s − ē_p/R_p|·u_T con medias sobre máscaras; u_comb = √(u_A² + u_B²); t = t_{0.95, n−1}.
  - H1x: sostenido si ē + t·u_comb ≤ 0; refutado si ē − t·u_comb > 0; si no, no concluyente. Con n < 5, no evaluable.
  - V5x: media R_p < media R_pers y media FIT_H ≥ 50 %; si no, H1x y A1x no evaluables.
  - A1x: sostenido si d̄1 + t·u_comb < 0; refutado si d̄1 − t·u_comb ≥ 0; si no, no concluyente.
  - E3x: Spearman entre e_k y la fracción del tiempo con las cuatro encendidas, intervalo bootstrap del 95 %
    (2000 remuestreos, semilla SEMILLA_BASE + 31). E4x: media del error medio del modelo suave, intervalo t del 95 %.
  - Sensibilidad: H1x con las máscaras nuevas más B y C (media de sus tres réplicas, desde c0_c1.json).
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats

PRUEBA = "--prueba" in sys.argv
sys.argv = [sys.argv[0]]                      # evaluar_c0_c1 en modo validación (inicialización desde el reposo)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import estimar_modelos as em  # noqa: E402
import evaluar_c0_c1 as cc    # noqa: E402
import evaluar_v5 as v5       # noqa: E402

RAIZ = em.RAIZ
SEN = RAIZ / "campana" / "senales"
RES = RAIZ / "campana" / "resultados"
SEMILLA_BASE = 20261104
U_T = 0.15 / np.sqrt(3)
N_MIN = 5


def sha256(ruta):
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()


def frac4(nombre_mascara):
    m = np.loadtxt(SEN / nombre_mascara, delimiter=",", skiprows=1)
    t = np.arange(0, 6000, 1.0)
    n = np.array([m[np.searchsorted(m[:, 0], x, side="right") - 1, 1:5].sum() for x in t])
    return float(np.mean(n == 4))


def corridas():
    """{etiqueta: (archivo part_1, archivo de máscara)}."""
    if PRUEBA:   # las 6 corridas de validación del Estudio 1, cada una tratada como una «máscara»
        out = {}
        for g in "BC":
            for j, a in enumerate(v5.VALIDACION[g], start=1):
                out[f"{g}{j}"] = (a, f"mascara_{g}.csv")
        return out
    mapa = json.loads((RAIZ / "datos_campana" / "extension_corridas_validas.json").read_text(encoding="utf-8"))
    return {k: (a, f"mascara_{k}.csv") for k, a in mapa.items()}


def por_mascara(archivo, mascara, bil, fo, p_prbs, kd_prbs):
    d = em.cargar(v5.CRUDOS / archivo)
    r = cc.evaluar_corrida(d, bil, fo)
    rv = v5.evaluar_corrida(d, p_prbs, kd_prbs)
    Rp, Rs = r["prbs"]["rmse_H"], r["suave"]["rmse_H"]
    M = max(1.5 * Rp, Rp + 0.5)
    return {"archivo": archivo, "sha256": sha256(v5.CRUDOS / archivo), "mascara": mascara,
            "n_t": r["n_t"], "R_p": Rp, "R_s": Rs, "R_fopdt": r["fopdt"]["rmse_H"],
            "R_pers": r["persistencia"]["rmse_H"], "FIT_H": rv["fit_H"], "s_T4": rv["s_T4"],
            "e_medio_suave": r["suave"]["error_medio"], "e_medio_prbs": r["prbs"]["error_medio"],
            "e_medio_fopdt": r["fopdt"]["error_medio"],
            "d": Rs - Rp, "M": M, "m": M - Rp, "e": Rs - Rp - (M - Rp), "d1": Rp - r["fopdt"]["rmse_H"],
            "frac4": frac4(mascara)}


def regla_media(x, ea, Ra, eb, Rb, umbral_estricto):
    """Media de x con u_comb (§5). Devuelve límites unilaterales al 95 %."""
    x = np.asarray(x, float)
    n = len(x)
    uA = float(np.std(x, ddof=1) / np.sqrt(n))
    uB = float(abs(ea / Ra - eb / Rb) * U_T)
    u = float(np.hypot(uA, uB))
    t = float(stats.t.ppf(0.95, n - 1))
    media = float(x.mean())
    return {"n": n, "media": media, "s": float(np.std(x, ddof=1)), "u_A": uA, "u_B": uB, "u_comb": u, "t": t,
            "limite_superior": media + t * u, "limite_inferior": media - t * u}


def h1x(r):
    if r["limite_superior"] <= 0:
        return "sostenido"
    if r["limite_inferior"] > 0:
        return "refutado"
    return "no concluyente"


def a1x(r):
    if r["limite_superior"] < 0:
        return "sostenido"
    if r["limite_inferior"] >= 0:
        return "refutado"
    return "no concluyente"


def main():
    bil, fo = cc.modelos()
    p_prbs, kd_prbs, _ = v5.modelo_prbs()
    filas = {k: por_mascara(a, m, bil, fo, p_prbs, kd_prbs) for k, (a, m) in corridas().items()}
    L = list(filas.values())
    n = len(L)
    arr = lambda c: np.array([f[c] for f in L])
    res = {"P5X": "v1.1", "prueba_estudio1": PRUEBA, "script_sha256": sha256(__file__),
           "dependencias_sha256": {m.__name__: sha256(m.__file__) for m in (em, cc, v5)},
           "modelos_sha256": sha256(v5.MODELOS), "por_mascara": filas}
    for k, f in filas.items():
        print(f"  {k}: R_p {f['R_p']:.3f} R_s {f['R_s']:.3f} d {f['d']:+.3f} m {f['m']:.2f} e {f['e']:+.3f} "
              f"d1 {f['d1']:+.3f} FIT {100 * f['FIT_H']:.1f} % frac4 {100 * f['frac4']:.1f} %")

    v5x = bool(arr("R_p").mean() < arr("R_pers").mean() and arr("FIT_H").mean() >= 0.5)
    res["V5x"] = {"media_R_p": float(arr("R_p").mean()), "media_R_pers": float(arr("R_pers").mean()),
                  "media_FIT_H": float(arr("FIT_H").mean()), "cumple": v5x}
    evaluable = v5x and n >= N_MIN
    rh = regla_media(arr("e"), arr("e_medio_suave").mean(), arr("R_s").mean(),
                     arr("e_medio_prbs").mean(), arr("R_p").mean(), False)
    rh["desenlace"] = h1x(rh) if evaluable else "no evaluable"
    rh["mascaras_con_e_menor_o_igual_0"] = int(np.sum(arr("e") <= 0))
    res["H1x"] = rh
    ra = regla_media(arr("d1"), arr("e_medio_prbs").mean(), arr("R_p").mean(),
                     arr("e_medio_fopdt").mean(), arr("R_fopdt").mean(), True)
    ra["desenlace"] = a1x(ra) if evaluable else "no evaluable"
    res["A1x"] = ra

    rho = float(stats.spearmanr(arr("e"), arr("frac4")).statistic)
    rng = np.random.default_rng(SEMILLA_BASE + 31)
    boot = []
    for _ in range(2000):
        i = rng.integers(0, n, n)
        if np.ptp(arr("frac4")[i]) > 0 and np.ptp(arr("e")[i]) > 0:
            boot.append(stats.spearmanr(arr("e")[i], arr("frac4")[i]).statistic)
    res["E3x"] = {"spearman": rho, "ic95_bootstrap": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
                  "remuestreos_validos": len(boot)}
    es = arr("e_medio_suave")
    tt = float(stats.t.ppf(0.975, n - 1))
    res["E4x"] = {"media_error_medio_suave": float(es.mean()),
                  "ic95": [float(es.mean() - tt * es.std(ddof=1) / np.sqrt(n)), float(es.mean() + tt * es.std(ddof=1) / np.sqrt(n))]}

    if not PRUEBA:   # sensibilidad con B y C (media de sus réplicas, Estudio 1)
        c01 = json.loads((RES / "c0_c1.json").read_text(encoding="utf-8"))
        e_bc = [c01["grupos"][g]["C0"]["d_media"] - c01["grupos"][g]["C0"]["m"] for g in "BC"]
        es_bc = [c01["grupos"][g]["C0"]["e_medio_a"] for g in "BC"]
        ep_bc = [c01["grupos"][g]["C0"]["e_medio_b"] for g in "BC"]
        Rs_bc = [c01["grupos"][g]["C0"]["R_a"] for g in "BC"]
        Rp_bc = [c01["grupos"][g]["C0"]["R_b"] for g in "BC"]
        x = list(arr("e")) + e_bc
        rs = regla_media(x, np.mean(list(es) + es_bc), np.mean(list(arr("R_s")) + Rs_bc),
                         np.mean(list(arr("e_medio_prbs")) + ep_bc), np.mean(list(arr("R_p")) + Rp_bc), False)
        rs["desenlace"] = h1x(rs)
        res["sensibilidad_con_B_y_C"] = rs

    print(f"V5x: {'cumple' if v5x else 'FALLA'} (R_p {res['V5x']['media_R_p']:.3f}, pers. {res['V5x']['media_R_pers']:.3f},"
          f" FIT {100 * res['V5x']['media_FIT_H']:.1f} %)")
    print(f"H1x: ē {rh['media']:+.3f} u_comb {rh['u_comb']:.3f} t {rh['t']:.3f} → [{rh['limite_inferior']:+.3f},"
          f" {rh['limite_superior']:+.3f}] {rh['desenlace']}; máscaras con e ≤ 0: {rh['mascaras_con_e_menor_o_igual_0']}/{n}")
    print(f"A1x: d̄1 {ra['media']:+.3f} → [{ra['limite_inferior']:+.3f}, {ra['limite_superior']:+.3f}] {ra['desenlace']}")
    print(f"E3x: Spearman {rho:+.2f} IC95 {np.round(res['E3x']['ic95_bootstrap'], 2)}; "
          f"E4x: error medio suave {res['E4x']['media_error_medio_suave']:+.3f} IC95 {np.round(res['E4x']['ic95'], 3)}")
    salida = RES / ("extension_prueba.json" if PRUEBA else "extension.json")
    salida.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"Guardado en {salida}")


if __name__ == "__main__":
    main()
