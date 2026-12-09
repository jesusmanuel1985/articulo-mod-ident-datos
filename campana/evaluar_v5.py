"""Compuerta V5 de P5 v1.11 (§4, §4.1): calidad del modelo de referencia bilineal-PRBS a H = 1000 s.

Uso:
    python evaluar_v5.py --prueba   # prueba del código SOLO con IS e IP (identificación); no lee la validación
    python evaluar_v5.py            # evaluación de V5 sobre VB r1–r3 y VC r1–r3 (se corre una sola vez)

Salida: campana/resultados/v5[_prueba_identificacion].json con RMSE_H del bilineal-PRBS y de la persistencia,
s_j y FIT_H por corrida, agregados por máscara, veredicto, SHA-256 de este script, del de estimación, del JSON
de modelos y de cada CSV.

Fijado por P5 v1.11:
  - §5.1: para cada instante t de la ventana (tras el transitorio de 900 s y hasta el final menos H), el bilineal
    se inicializa con T1–T4 medidas en t, corregidas por b_i, y se simula H con las entradas medidas (caudal,
    Q_i de E8, T0 y T_amb, con el retardo global d); el error es T̂4(t + H) − T4(t + H) corregida.
  - §4.1: persistencia T̂4(t + H) = T4(t), en los mismos t. Por máscara, R_p y R_pers son las medias de RMSE_H
    sobre las réplicas; cumple si R_p < R_pers. FIT_H,j = 1 − RMSE_H,j / s_j, con s_j la desviación estándar
    muestral (n − 1) de la T4 medida en t + H; FIT_H de la máscara = media de los FIT_H,j; cumple si ≥ 50 %.
    Si falla en al menos una máscara, INV de la identificación.
  - Modelo congelado: `campana/modelos/estimacion.json` (bilineal_prbs), sin reajuste. El preprocesamiento
    (grilla de Ts = 2.2 s, b_i, Q_i, exclusiones de §3) y la simulación son las funciones del script congelado
    `estimar_modelos.py` (P1, P2, P11, P13), importadas sin cambios.

Detalles de implementación que P5 no fija, aprobados por el autor el 2026-12-09 antes de leer la validación:
  E1  H en la grilla: round(1000 / Ts) = 455 pasos = 1001.0 s, el múltiplo de Ts más cercano a 1000 s.
  E2  Primer t: el mismo índice que el registro útil de la estimación, round(900 / Ts) = 409 (t = 899.8 s);
      último t: el que cumple t + H ≤ último punto de la grilla (5999.4 s).
  E3  Exclusiones (§3, P11): un t entra si el punto de la grilla en t y el de t + H son válidos.
  E4  La persistencia y s_j usan la T4 corregida de la grilla (interpolación lineal, P1); como b_4 es constante,
      ni RMSE_H de la persistencia ni s_j cambian por la corrección.
  E5  El retardo d se aplica a las entradas igual que en la estimación (`retrasar`, que antes del inicio repite
      el primer valor); para t ≥ 899.8 s el retardo de 28.6 s solo usa datos propios de la corrida.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estimar_modelos as em  # noqa: E402  (congelado: P1, P2, P11, P13 y simulación)

RAIZ = Path(__file__).resolve().parent.parent
CRUDOS = RAIZ / "datos_campana" / "crudos"
MODELOS = RAIZ / "campana" / "modelos" / "estimacion.json"
PRUEBA = "--prueba" in sys.argv

H_S = 1000.0
H = int(round(H_S / em.TS))                 # E1: 455 pasos
I0 = int(round(em.T_UTIL / em.TS))          # E2: 409

VALIDACION = {
    "B": ["P5v1.10_VB_r1_run_18_Test_taken_at_2026-12-06_14-55-47_part_1.csv",
          "P5v1.10_VB_r2_run_18_Test_taken_at_2026-12-07_11-44-05_part_1.csv",
          "P5v1.10_VB_r3_run_18_Test_taken_at_2026-12-08_09-27-29_part_1.csv"],
    "C": ["P5v1.10_VC_r1_run_18_Test_taken_at_2026-12-06_16-49-37_part_1.csv",
          "P5v1.10_VC_r2_run_18_Test_taken_at_2026-12-07_09-53-55_part_1.csv",
          "P5v1.10_VC_r3_run_18_Test_taken_at_2026-12-08_11-17-59_part_1.csv"],
}
IDENTIFICACION = {"IS": [em.DATOS["IS"].name], "IP": [em.DATOS["IP"].name]}


def sha256(ruta):
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()


def modelo_prbs():
    m = json.loads(MODELOS.read_text(encoding="utf-8"))["bilineal_prbs"]
    p = np.array([m["parametros"][k] for k in em.NOMBRES_BIL])
    kd = int(round(m["retardo_s"] / em.TS))
    return p, kd, m


def evaluar_corrida(d, p, kd):
    n = len(d["t"])
    ts = [i for i in range(I0, n - H) if d["valido"][i] and d["valido"][i + H]]          # E2, E3
    pred = np.array([em.simular_bil(p, d, kd, i, i + H + 1)[-1, 3] for i in ts])         # §5.1
    obj = d["T"][np.array(ts) + H, 3]
    pers = d["T"][np.array(ts), 3]                                                       # E4
    rmse_p = float(np.sqrt(np.mean((pred - obj) ** 2)))
    rmse_pers = float(np.sqrt(np.mean((pers - obj) ** 2)))
    s = float(np.std(obj, ddof=1))
    return {"n_t": len(ts), "t_primero_s": round(ts[0] * em.TS, 1), "t_ultimo_s": round(ts[-1] * em.TS, 1),
            "rmse_H_prbs": rmse_p, "rmse_H_persistencia": rmse_pers, "s_T4": s, "fit_H": 1 - rmse_p / s,
            "error_medio_prbs": float(np.mean(pred - obj))}


def main():
    p, kd, m = modelo_prbs()
    grupos = IDENTIFICACION if PRUEBA else VALIDACION
    res = {"P5": "v1.11", "prueba_identificacion": PRUEBA, "H_s": H_S, "H_pasos": H, "H_efectivo_s": round(H * em.TS, 1),
           "script_sha256": sha256(__file__), "estimar_modelos_sha256": sha256(em.__file__),
           "modelos_sha256": sha256(MODELOS), "retardo_s": m["retardo_s"], "grupos": {}}
    for g, archivos in grupos.items():
        corridas = {}
        for a in archivos:
            ruta = CRUDOS / a
            r = evaluar_corrida(em.cargar(ruta), p, kd)
            r["sha256"] = sha256(ruta)
            corridas[a] = r
            print(f"  {g} {a[:16]}: n_t {r['n_t']}  RMSE_H prbs {r['rmse_H_prbs']:.3f}  persist. "
                  f"{r['rmse_H_persistencia']:.3f}  s {r['s_T4']:.3f}  FIT_H {100 * r['fit_H']:.1f} %", flush=True)
        R_p = float(np.mean([c["rmse_H_prbs"] for c in corridas.values()]))
        R_pers = float(np.mean([c["rmse_H_persistencia"] for c in corridas.values()]))
        fit = float(np.mean([c["fit_H"] for c in corridas.values()]))
        cumple = (R_p < R_pers) and (fit >= 0.5)
        res["grupos"][g] = {"corridas": corridas, "R_p": R_p, "R_pers": R_pers, "supera_persistencia": R_p < R_pers,
                            "FIT_H": fit, "FIT_H_ge_50": fit >= 0.5, "cumple_V5": cumple}
        print(f"  {g}: R_p {R_p:.3f}  R_pers {R_pers:.3f}  FIT_H {100 * fit:.1f} %  -> "
              f"{'cumple' if cumple else 'FALLA'}", flush=True)
    if not PRUEBA:
        res["V5"] = "cumple" if all(v["cumple_V5"] for v in res["grupos"].values()) else "FALLA: identificación INV (§4.1)"
        print("V5:", res["V5"])
    salida = RAIZ / "campana" / "resultados" / ("v5_prueba_identificacion.json" if PRUEBA else "v5.json")
    salida.parent.mkdir(exist_ok=True)
    salida.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"Guardado en {salida}")


if __name__ == "__main__":
    main()
