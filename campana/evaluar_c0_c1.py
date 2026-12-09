"""Claims C0 y C1 de P5 v1.11 (§5.1–§5.4): RMSE_H a H = 1000 s de los tres modelos congelados.

Uso:
    python evaluar_c0_c1.py --prueba   # prueba del código SOLO con IS e IP (identificación); no lee la validación
    python evaluar_c0_c1.py            # evaluación sobre VB r1–r3 y VC r1–r3 (se corre una sola vez)

Salida: campana/resultados/c0_c1[_prueba_identificacion].json con RMSE_H y error medio por corrida y modelo,
agregados, incertidumbre (§5.2) y desenlace por máscara y combinado (§5.3, §5.4); SHA-256 de este script, de
`estimar_modelos.py`, de `evaluar_v5.py`, del JSON de modelos y de cada CSV.

Fijado por P5 v1.11:
  - §5.1: en cada t de la ventana (900 s hasta el final menos H) se predice T4(t + H) con las entradas medidas.
    Bilineal (suave y PRBS): se inicializa con T1–T4 medidas en t, corregidas por b_i, y se simula H con las
    entradas medidas (retardo global d de cada rama). FOPDT-PRBS: se simula de forma continua en toda la corrida
    (salida y) y se ancla: T̂4(t + H) = T4(t) + [y(t + H) − y(t)]. Todos contra la misma T4 medida.
    RMSE_H por réplica; agregación: media sobre las n_rep réplicas de cada máscara, por modelo.
  - §5.2: d_j = RMSE_H,j(suave) − RMSE_H,j(PRBS); u_A = σ_d/√n_rep; u_B = |ē_s/R_s − ē_p/R_p|·u_T con
    u_T = 0.15/√3 °C; u_comb = √(u_A² + u_B²).
  - §5.3 (C0): R_p, R_s medias; M = máx(1.5·R_p, R_p + 0.5); m = M − R_p; d̄ = R_s − R_p. Orden 0 (V5) ya
    evaluado (cumple, `campana/resultados/v5.json`). 1: σ_d > m/2 → no concluyente; 2: d̄ + u_comb ≤ m →
    sostenido; 3: d̄ − u_comb > m → NEG; 4: resto → no concluyente. Combinación de B y C con la tabla de §5.3.
  - §5.4 (C1): d₁,j = RMSE_H,j(bilineal-PRBS) − RMSE_H,j(FOPDT-PRBS), u_comb como en §5.2 con los modelos de
    C1. Sostenido si d̄₁ + u_comb < 0; NEG si d̄₁ − u_comb ≥ 0; si no, no concluyente. Misma combinación.
  - §2.4 y §5.0 (v1.9): en VB y VC el FOPDT parte en régimen permanente con las entradas del reposo (300 L/h y
    potencias nulas), no con las de t = 0.
  - Modelos congelados en `campana/modelos/estimacion.json`; preprocesamiento y simulación del script congelado
    `estimar_modelos.py` (P1, P2, P9, P11, P13) y la ventana, H y exclusiones de `evaluar_v5.py` (E1–E5,
    aprobados el 2026-12-09), importados sin cambios.

Detalles de implementación que P5 no fija, aprobados por el autor el 2026-12-09 antes de leer la validación:
  F1  Mismos instantes t para los tres modelos y la persistencia: los de V5 (E1–E3).
  F2  u_B por máscara con las medias de la máscara: ē_s y ē_p = media sobre las réplicas del error medio
      (predicción − medición) de cada modelo; R_s, R_p las mismas medias de RMSE_H de la regla.
  F3  FOPDT en la validación: antes de t = 0 (estado inicial y entradas retrasadas que caen antes del inicio)
      las entradas son las del reposo, 300 L/h y Q = 0 kW (§2.4, v1.9). En la prueba con IS e IP se usa la
      regla original P9 (entrada de t = 0), para reproducir la estimación.
  F4  Desigualdades tal cual las escribe P5: C0 sostenido con ≤ y NEG con >; C1 sostenido con < y NEG con ≥.
  F5  Se informa también la persistencia y E7 (RMSE_H por tramo de caudal medio en [t, t + H], C4,
      exploratorio), sin regla de desenlace en este script.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from scipy.signal import lfilter, lfilter_zi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estimar_modelos as em  # noqa: E402  (congelado)
import evaluar_v5 as v5       # noqa: E402  (fijado: ventana, H, exclusiones, archivos)

RAIZ = em.RAIZ
PRUEBA = "--prueba" in sys.argv
H, I0 = v5.H, v5.I0
U_T = 0.15 / np.sqrt(3)
U_REPOSO = np.array([300.0, 0.0, 0.0, 0.0, 0.0])     # F3: L/h, kW
TRAMOS_E7 = [(200, 267), (267, 333), (333, 400)]


def sha256(ruta):
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()


def modelos():
    m = json.loads(v5.MODELOS.read_text(encoding="utf-8"))
    bil = {}
    for nombre, clave in (("suave", "bilineal_suave"), ("prbs", "bilineal_prbs")):
        b = m[clave]
        bil[nombre] = (np.array([b["parametros"][k] for k in em.NOMBRES_BIL]), int(round(b["retardo_s"] / em.TS)))
    f = m["fopdt_prbs"]
    p = np.array([f["parametros"][k] for k in em.NOMBRES_FO])
    kds = [int(round(f["retardos_s"][c] / em.TS)) for c in em.NOMBRES_CANAL]
    po = f["punto_operacion_IP"]
    uop = np.array([po["caudal_L_h"]] + [po[f"Q{i}_kW"] for i in range(1, 5)])
    return bil, (p, kds, uop)


def simular_fopdt_desde(p, U, uop, kds, u_ini):
    """Como em.simular_fopdt (P9), pero con régimen permanente y relleno previo a t = 0 con u_ini (F3)."""
    y = np.zeros(len(U))
    for j in range(5):
        u0 = u_ini[j] - uop[j]
        u = U[:, j] - uop[j]
        if kds[j]:
            u = np.concatenate([np.full(kds[j], u0), u[:-kds[j]]])
        a = np.exp(-em.TS / p[5 + j])
        b, den = [0.0, p[j] * (1 - a)], [1.0, -a]
        yj, _ = lfilter(b, den, u, zi=lfilter_zi(b, den) * u0)
        y += yj
    return y


def instantes(d):
    n = len(d["t"])
    return np.array([i for i in range(I0, n - H) if d["valido"][i] and d["valido"][i + H]])   # F1 (= V5)


def evaluar_corrida(d, bil, fo):
    ts = instantes(d)
    obj = d["T"][ts + H, 3]
    pred = {}
    for nombre, (p, kd) in bil.items():
        pred[nombre] = np.array([em.simular_bil(p, d, kd, i, i + H + 1)[-1, 3] for i in ts])
    p, kds, uop = fo
    U = em.entradas_fopdt(d)
    u_ini = U[0] if PRUEBA else U_REPOSO                                                  # F3
    y = simular_fopdt_desde(p, U, uop, kds, u_ini)
    pred["fopdt"] = d["T"][ts, 3] + (y[ts + H] - y[ts])
    pred["persistencia"] = d["T"][ts, 3]
    out = {"n_t": int(len(ts))}
    for nombre, pr in pred.items():
        e = pr - obj
        out[nombre] = {"rmse_H": float(np.sqrt(np.mean(e ** 2))), "error_medio": float(np.mean(e))}
    # F5: E7 por tramo de caudal medio en [t, t + H]
    cs = np.concatenate([[0.0], np.cumsum(d["flujo"])])
    qm = (cs[ts + H + 1] - cs[ts]) / (H + 1)
    out["E7_suave"] = {}
    for a, b in TRAMOS_E7:
        sel = (qm >= a) & (qm < b) if b < 400 else (qm >= a) & (qm <= b)
        e = pred["suave"][sel] - obj[sel]
        out["E7_suave"][f"{a}-{b}"] = {"n_t": int(sel.sum()),
                                       "rmse_H": float(np.sqrt(np.mean(e ** 2))) if sel.any() else None}
    return out


def incertidumbre(corridas, mod_a, mod_b):
    """§5.2 para la diferencia mod_a − mod_b (F2)."""
    ra = np.array([c[mod_a]["rmse_H"] for c in corridas])
    rb = np.array([c[mod_b]["rmse_H"] for c in corridas])
    ea = np.mean([c[mod_a]["error_medio"] for c in corridas])
    eb = np.mean([c[mod_b]["error_medio"] for c in corridas])
    dj = ra - rb
    n = len(dj)
    sd = float(np.std(dj, ddof=1)) if n > 1 else float("nan")
    uA = sd / np.sqrt(n)
    uB = abs(ea / ra.mean() - eb / rb.mean()) * U_T
    return {"R_a": float(ra.mean()), "R_b": float(rb.mean()), "d_j": dj.tolist(), "d_media": float(dj.mean()),
            "sigma_d": sd, "u_A": float(uA), "u_B": float(uB), "u_comb": float(np.sqrt(uA ** 2 + uB ** 2)),
            "e_medio_a": float(ea), "e_medio_b": float(eb)}


def regla_c0(inc):
    R_p, dm, sd, u = inc["R_b"], inc["d_media"], inc["sigma_d"], inc["u_comb"]
    M = max(1.5 * R_p, R_p + 0.5)
    m = M - R_p
    if sd > m / 2:
        des, orden = "no concluyente", 1
    elif dm + u <= m:
        des, orden = "sostenido", 2
    elif dm - u > m:
        des, orden = "NEG", 3
    else:
        des, orden = "no concluyente", 4
    return {"M": M, "m": m, "m_medios": m / 2, "desenlace": des, "orden": orden}


def regla_c1(inc):
    dm, u = inc["d_media"], inc["u_comb"]
    if dm + u < 0:
        des = "sostenido"
    elif dm - u >= 0:
        des = "NEG"
    else:
        des = "no concluyente"
    return {"desenlace": des}


def combinar(b, c):
    """Tabla de combinación de §5.3 (también para C1, §5.4)."""
    if b == c:
        return b if b != "no concluyente" else "no concluyente"
    if "sostenido" in (b, c):
        return f"PAR (sostenido en {'B' if b == 'sostenido' else 'C'})"
    return "no concluyente"     # NEG + no concluyente


def main():
    bil, fo = modelos()
    grupos = v5.IDENTIFICACION if PRUEBA else v5.VALIDACION
    res = {"P5": "v1.11", "prueba_identificacion": PRUEBA, "H_pasos": H, "H_efectivo_s": round(H * em.TS, 1),
           "script_sha256": sha256(__file__), "estimar_modelos_sha256": sha256(em.__file__),
           "evaluar_v5_sha256": sha256(v5.__file__), "modelos_sha256": sha256(v5.MODELOS), "grupos": {}}
    for g, archivos in grupos.items():
        corridas = {}
        for a in archivos:
            ruta = v5.CRUDOS / a
            r = evaluar_corrida(em.cargar(ruta), bil, fo)
            r["sha256"] = sha256(ruta)
            corridas[a] = r
            print(f"  {g} {a[:16]}: n_t {r['n_t']}  suave {r['suave']['rmse_H']:.3f}  prbs {r['prbs']['rmse_H']:.3f}"
                  f"  fopdt {r['fopdt']['rmse_H']:.3f}  persist. {r['persistencia']['rmse_H']:.3f}", flush=True)
        lista = list(corridas.values())
        c0 = incertidumbre(lista, "suave", "prbs")
        c1 = incertidumbre(lista, "prbs", "fopdt")
        grupo = {"corridas": corridas, "C0": {**c0, **({} if PRUEBA else regla_c0(c0))},
                 "C1": {**c1, **({} if PRUEBA else regla_c1(c1))}}
        res["grupos"][g] = grupo
        print(f"  {g}: C0 R_s {c0['R_a']:.3f} R_p {c0['R_b']:.3f} d {c0['d_media']:+.3f} u_comb {c0['u_comb']:.3f}"
              f" | C1 R_bil {c1['R_a']:.3f} R_fo {c1['R_b']:.3f} d1 {c1['d_media']:+.3f} u_comb {c1['u_comb']:.3f}",
              flush=True)
        if not PRUEBA:
            print(f"     C0 {g}: m {grupo['C0']['m']:.3f} → {grupo['C0']['desenlace']} (orden {grupo['C0']['orden']});"
                  f"  C1 {g}: {grupo['C1']['desenlace']}", flush=True)
    if not PRUEBA:
        G = res["grupos"]
        res["C0"] = combinar(G["B"]["C0"]["desenlace"], G["C"]["C0"]["desenlace"])
        res["C1"] = combinar(G["B"]["C1"]["desenlace"], G["C"]["C1"]["desenlace"])
        print("C0:", res["C0"], " C1:", res["C1"])
    salida = RAIZ / "campana" / "resultados" / ("c0_c1_prueba_identificacion.json" if PRUEBA else "c0_c1.json")
    salida.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"Guardado en {salida}")


if __name__ == "__main__":
    main()
