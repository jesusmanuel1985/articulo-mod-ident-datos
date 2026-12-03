"""Estimación de los tres modelos de P5 v1.7 §5.0: bilineal-suave (IS), bilineal-PRBS (IP) y FOPDT-PRBS (IP).

Uso:
    python estimar_modelos.py            # estimación completa (la que se congela)
    python estimar_modelos.py --rapido   # prueba del código: grilla de retardos gruesa, menos inicios y remuestreos

Salida: campana/modelos/estimacion[_rapida].json con parámetros, costo, retardos, intervalos bootstrap,
hash SHA-256 de este script y de los CSV de entrada. Solo usa IS e IP: no lee datos de validación.

Fijado por P5 §5.0 (v1.8, congelada el 2026-12-03):
  - Bilineal en variables absolutas: C_i dT_i/dt = ṁ·cp·(T_{i-1} − T_i) + g_i·Q_i − h_i·(T_i − T_amb), i = 1…4,
    con ṁ medido (Flow1, sin filtrar, PA2), T_0 = T inlet medida, Q_i = estado_i·R_i·I_i² (E8, §1.1) y
    T_amb **medida** (columna `T amb`), con el mismo retardo global d que las demás entradas (v1.8).
    Ecuación de medición: T_i,medida = T_i + b_i, con b_i el desfase de cada sensor relativo al de entrada,
    FIJADO antes de la identificación con las ventanas sin potencia de NL (v1.8, P13) y restado de T1–T4
    en el preprocesamiento. Retardo global d en grilla 0–200 s cada Ts; demás parámetros para cada d;
    se queda el de menor costo.
  - Error de simulación libre de T1–T4 sobre el registro útil (tras 900 s); parámetros positivos y acotados;
    paso Ts; 10 inicios aleatorios con semilla fija; mismo procedimiento en ambas ramas (PA3).
  - Bootstrap por bloques de 1000 s, cada bloque simulado desde las T medidas en su inicio, 200 remuestreos con
    reposición, reestimación desde el óptimo, intervalo al 95 % por percentiles.
  - FOPDT: T4 = suma de 5 canales de primer orden con retardo (caudal medido y 4 potencias), en desviación
    respecto del punto de operación de IP (medias tras 900 s); mismo criterio de error de simulación;
    retardos en grilla 0–200 s cada Ts.

PROPUESTAS de implementación que P5 no fija (pendientes de aprobación del autor antes de congelar):
  P1  Grilla temporal uniforme de Ts = 2.2 s sobre t_corrida (0–6000 s). Temperaturas por interpolación
      lineal; caudal y potencia por retención de orden cero (valor de la última muestra), porque cambian
      en escalón.
  P2  Integración del bilineal por Euler implícito, etapa por etapa (T_{i-1} del mismo instante): estable
      para cualquier C_i > 0 dentro de las cotas.
  P3  Simulación del bilineal desde las T1–T4 corregidas (medida − b_i) en t = 900 s (inicio del registro
      útil); las entradas retrasadas usan datos anteriores a 900 s.
  P4  Costo del bilineal: suma de cuadrados de los errores de T1, T2, T3 y T4, con igual peso.
  P5  Constantes: ρ = 0.997 kg/L, cp = 4181 J/(kg·K) (agua a ≈ 25 °C); ṁ = Flow1 [L/h]·ρ/3600.
  P6  Cotas del bilineal: C_i en [1, 200] kJ/K; g_i en [0.1, 1.5] (admite el error de escala de potencia
      de L5, ±9 % en R2); h_i en [0, 500] W/K.
  P7  Inicios aleatorios: uniformes dentro de las cotas (log-uniformes para C_i y τ), semilla 20261111
      (SEMILLA_BASE + 7 de generar_senales.py). Los mismos 10 inicios para cada d y para ambas ramas.
  P8  Bootstrap: 5 bloques (900–1900, …, 3900–4900 y 4900–6000 s; el último absorbe los 100 s sobrantes);
      d fijo en el óptimo de la rama; semilla 20261112.
  P9  FOPDT: unidades L/h y kW; cotas K_caudal en [−0.2, 0.2] °C/(L/h), K_potencia en [0, 20] °C/kW,
      τ en [10, 3000] s. Discretización exacta con retención de orden cero; estados iniciales en régimen
      permanente con la entrada de t = 0. Costo: errores de T4 tras 900 s.
  P10 FOPDT, búsqueda de los 5 retardos: la grilla completa (91⁵ combinaciones) no es abordable. Búsqueda
      coordenada: se parte de todos los retardos en 0; en cada pasada se recorre la grilla de un canal con
      los demás fijos (ajuste desde el óptimo vigente) y se adopta el mejor; se repite hasta que ninguna
      pasada cambie un retardo (máx. 5 pasadas). Con los retardos finales, ajuste con los 10 inicios.
  P11 Exclusiones de §3: un punto de la grilla se excluye del costo si la muestra cruda más cercana lo está.
  P12 Correlación de los parámetros del bilineal: en el óptimo, desde el jacobiano ((JᵀJ)⁻¹ normalizada), y
      entre los remuestreos bootstrap. Se informa, no cambia la estimación.
  P13 Desfases b_i (v1.8, opción i-a del autor): media de T_i − T inlet en las 6 ventanas sin potencia de
      NL200, NL400 y NL300 ([900, 1200) y [3300, 3600) s de cada bloque, §5.5), sin seleccionar ventanas;
      la desviación estándar entre ventanas se informa como incertidumbre. Constante, relativa al sensor de
      entrada y válida cerca de 20 °C; varía con el caudal (≈ 0.4–1.0 °C menor a 200 L/h): limitación declarada.
"""
import csv
import hashlib
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
from scipy.signal import lfilter, lfilter_zi

RAIZ = Path(__file__).resolve().parent.parent
CRUDOS = RAIZ / "datos_campana" / "crudos"
NL = [CRUDOS / "P5v1.7_NL200_r1_run_18_Test_taken_at_2026-12-02_08-04-08_part_1.csv",
      CRUDOS / "P5v1.7_NL400_r1_run_18_Test_taken_at_2026-12-02_09-11-22_part_1.csv",
      CRUDOS / "P5v1.7_NL300_r1_run_18_Test_taken_at_2026-12-02_10-20-19_part_1.csv"]
VENTANAS_NL = [(900, 1200), (3300, 3600)]
DATOS = {
    "IS": CRUDOS / "P5v1.7_IS_r1_run_18_Test_taken_at_2026-12-02_16-31-15_part_1.csv",
    "IP": CRUDOS / "P5v1.7_IP_r1_run_18_Test_taken_at_2026-12-02_14-24-01_part_1.csv",
}
RAPIDO = "--rapido" in sys.argv

TS = 2.2                    # s (P1)
DURACION = 6000.0           # s
T_UTIL = 900.0              # s, §3
RHO, CP = 0.997, 4181.0     # kg/L, J/(kg·K) (P5)
R_OHM = np.array([17.2, 17.7, 17.6, 17.6])
S_CAL = np.array([37.31, 42.88, 38.75, 37.87])
N0_CAL = np.array([5.05, 4.15, 4.22, 4.05])

GRILLA_D = np.arange(0, int(200 / TS) + 1)          # índices de retardo: 0–198 s cada Ts
if RAPIDO:
    GRILLA_D = GRILLA_D[::10]
N_INICIOS = 2 if RAPIDO else 10
N_BOOT = 10 if RAPIDO else 200
BLOQUES_S = [(900, 1900), (1900, 2900), (2900, 3900), (3900, 4900), (4900, 6000)]  # P8
SEMILLA_INICIOS, SEMILLA_BOOT = 20261111, 20261112
CHUNK = 200                 # pasos por tramo en la recurrencia vectorizada

# Cotas del bilineal (P6): [C1..C4 (kJ/K), g1..g4, h1..h4 (W/K)]
LB_BIL = np.array([1.0] * 4 + [0.1] * 4 + [0.0] * 4)
UB_BIL = np.array([200.0] * 4 + [1.5] * 4 + [500.0] * 4)
# Cotas del FOPDT (P9): [K_caudal, K_Q1..K_Q4, τ_caudal, τ_Q1..τ_Q4]
LB_FO = np.array([-0.2] + [0.0] * 4 + [10.0] * 5)
UB_FO = np.array([0.2] + [20.0] * 4 + [3000.0] * 5)


# ------------------------------------------------------------------ datos
def sha256(ruta):
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()


def desfases_nl():
    """P13: b_i = media de T_i − T inlet en las 6 ventanas sin potencia de NL. Devuelve (b, DE, por ventana)."""
    filas = []
    for ruta in NL:
        rr = [r for r in csv.DictReader(open(ruta, encoding="utf-8")) if r["fase"] == "ensayo"]
        t = np.array([float(r["t_corrida (s)"]) for r in rr])
        dif = np.array([[float(r[c]) - float(r["T inlet"]) for c in ("Tp1", "Tp2", "Tp3", "Tp4")] for r in rr])
        for a, b in VENTANAS_NL:
            filas.append(dif[(t >= a) & (t < b)].mean(0))
    filas = np.array(filas)
    return filas.mean(0), filas.std(0, ddof=1), filas


DESFASE, DESFASE_DE, DESFASE_VENTANAS = desfases_nl()


def cargar(ruta):
    """Corrida en la grilla uniforme (P1). Devuelve un dict de arreglos de largo n."""
    filas = [r for r in csv.DictReader(open(ruta, encoding="utf-8")) if r["fase"] == "ensayo"]
    col = lambda c: np.array([float(r[c]) for r in filas])
    t = col("t_corrida (s)")
    T = np.column_stack([col(c) for c in ("Tp1", "Tp2", "Tp3", "Tp4")]) - DESFASE   # P13
    T0, flujo, sp = col("T inlet"), col("Flow1"), col("sp F1")
    estado = np.column_stack([col(f"hr{k}-state") for k in range(1, 5)])
    cuentas = np.column_stack([col(f"Current sensor {k}") / 0.02 for k in range(1, 5)])
    I = (cuentas - N0_CAL) / S_CAL
    Q = estado * R_OHM * I ** 2                                      # W
    temps = np.column_stack([T, T0])
    # §3: fallo de sensor (T fuera de 0–100 °C, caudal fuera de 0–500 L/h, corriente sobre 20 A) y saturación.
    # La corriente negativa (cuentas bajo N0 con la resistencia apagada) no se excluye: Q = 0 con estado 0.
    excl = (((temps < 0) | (temps > 100)).any(1) | (flujo < 0) | (flujo > 500) | (I > 20).any(1)
            | (flujo > 420) | (sp > 400))

    tg = np.arange(0, DURACION + 1e-9, TS)
    ultimo = np.clip(np.searchsorted(t, tg, side="right") - 1, 0, len(t) - 1)   # retención de orden cero
    cercano = np.clip(np.searchsorted(t, tg), 0, len(t) - 1)
    previo = np.clip(cercano - 1, 0, len(t) - 1)
    cercano = np.where(np.abs(t[previo] - tg) < np.abs(t[cercano] - tg), previo, cercano)
    return {
        "t": tg,
        "T": np.column_stack([np.interp(tg, t, T[:, i]) for i in range(4)]),
        "T0": np.interp(tg, t, T0),
        "Tamb": np.interp(tg, t, col("T amb")),
        "mcp": flujo[ultimo] * RHO / 3600 * CP,                     # W/K
        "flujo": flujo[ultimo],                                    # L/h
        "Q": Q[ultimo],                                            # W
        "valido": ~excl[cercano],
        "n_crudas": len(t),
    }


def retrasar(x, kd):
    """x(t − kd·Ts); antes del inicio se repite el primer valor."""
    if kd == 0:
        return x
    return np.concatenate([np.repeat(x[:1], kd, axis=0), x[:-kd]], axis=0)


# ------------------------------------------------------------------ bilineal
def recurrencia(a, b, x0):
    """x_k = a_k·x_{k−1} + b_k, k = 1…n, vectorizada por tramos (a_k en (0, 1), b_k ≥ 0)."""
    x = np.empty(len(a))
    for i in range(0, len(a), CHUNK):
        aa, bb = a[i:i + CHUNK], b[i:i + CHUNK]
        L = np.cumsum(np.log(aa))
        x[i:i + CHUNK] = np.exp(L) * (x0 + np.cumsum(bb * np.exp(-L)))
        x0 = x[i + len(aa) - 1]
    return x


def simular_bil(p, d, kd, i0, i1):
    """Simula T1–T4 en los índices i0…i1−1 partiendo de las T corregidas en i0 (P2, P3, P13)."""
    C, g, h = p[0:4] * 1e3, p[4:8], p[8:12]
    mcp = retrasar(d["mcp"], kd)[i0 + 1:i1]
    Tin = retrasar(d["T0"], kd)[i0 + 1:i1]
    Ta = retrasar(d["Tamb"], kd)[i0 + 1:i1]
    Q = retrasar(d["Q"], kd)[i0 + 1:i1]
    sal = np.empty((i1 - i0, 4))
    previa = Tin
    for i in range(4):
        den = C[i] + TS * (mcp + h[i])
        a = C[i] / den
        b = TS * (mcp * previa + g[i] * Q[:, i] + h[i] * Ta) / den
        sal[0, i] = d["T"][i0, i]
        sal[1:, i] = recurrencia(a, b, d["T"][i0, i])
        previa = sal[1:, i]
    return sal


def tramos_utiles(d):
    i0 = int(round(T_UTIL / TS))
    return [(i0, len(d["t"]))]


def residuos_bil(p, d, kd, tramos):
    r = []
    for i0, i1 in tramos:
        e = simular_bil(p, d, kd, i0, i1) - d["T"][i0:i1]
        r.append(e[d["valido"][i0:i1]].ravel())
    return np.concatenate(r)


def ajustar(fun, x0, lb, ub, args):
    res = least_squares(fun, np.clip(x0, lb, ub), bounds=(lb, ub), args=args, x_scale="jac",
                        method="trf", max_nfev=400)
    return res.x, float(np.sum(res.fun ** 2)), res.fun.size


def correlacion_jacobiano(fun, x, args):
    """P12: correlación de los parámetros en el óptimo, (JᵀJ)⁻¹ normalizada (jacobiano por diferencias)."""
    f0 = fun(x, *args)
    J = np.empty((f0.size, x.size))
    for j in range(x.size):
        dx = 1e-6 * max(abs(x[j]), 1e-3)
        xp = x.copy()
        xp[j] += dx
        J[:, j] = (fun(xp, *args) - f0) / dx
    cov = np.linalg.pinv(J.T @ J)
    s = np.sqrt(np.diag(cov))
    return cov / np.outer(s, s)


def inicios(lb, ub, log_idx, n, semilla):
    rng = np.random.default_rng(semilla)
    xs = []
    for _ in range(n):
        u = rng.random(len(lb))
        x = lb + u * (ub - lb)
        for j in log_idx:
            x[j] = np.exp(np.log(lb[j]) + u[j] * (np.log(ub[j]) - np.log(lb[j])))
        xs.append(x)
    return xs


INICIOS_BIL = inicios(LB_BIL, UB_BIL, range(4), N_INICIOS, SEMILLA_INICIOS)


def _bil_un_d(arg):
    rama, kd = arg
    d = DATOS_CARGADOS[rama]
    mejor = None
    for x0 in INICIOS_BIL:
        x, costo, n = ajustar(residuos_bil, x0, LB_BIL, UB_BIL, (d, kd, tramos_utiles(d)))
        if mejor is None or costo < mejor[1]:
            mejor = (x, costo, n)
    return kd, mejor


def _bil_boot(arg):
    rama, kd, x_opt, elegidos = arg
    d = DATOS_CARGADOS[rama]
    idx = [(int(round(a / TS)), min(int(round(b / TS)), len(d["t"]))) for a, b in (BLOQUES_S[k] for k in elegidos)]
    x, _, _ = ajustar(residuos_bil, x_opt, LB_BIL, UB_BIL, (d, kd, idx))
    return x


# ------------------------------------------------------------------ FOPDT
def entradas_fopdt(d):
    return np.column_stack([d["flujo"], d["Q"] / 1e3])            # L/h, kW


def simular_fopdt(p, U, uop, kds):
    """Suma de 5 canales de primer orden (P9). Devuelve la desviación de T4."""
    y = np.zeros(len(U))
    for j in range(5):
        u = retrasar(U[:, j] - uop[j], kds[j])
        a = np.exp(-TS / p[5 + j])
        b, den = [0.0, p[j] * (1 - a)], [1.0, -a]
        yj, _ = lfilter(b, den, u, zi=lfilter_zi(b, den) * u[0])
        y += yj
    return y


def residuos_fopdt(p, U, uop, y4op, T4, kds, valido, i0):
    e = (y4op + simular_fopdt(p, U, uop, kds) - T4)[i0:]
    return e[valido[i0:]]


INICIOS_FO = inicios(LB_FO, UB_FO, range(5, 10), N_INICIOS, SEMILLA_INICIOS)


def _fo_args(kds):
    d = DATOS_CARGADOS["IP"]
    U = entradas_fopdt(d)
    i0 = int(round(T_UTIL / TS))
    uop, y4op = U[i0:].mean(0), d["T"][i0:, 3].mean()
    return (U, uop, y4op, d["T"][:, 3], tuple(kds), d["valido"], i0), uop, y4op


def _fo_un_candidato(arg):
    kds, x0 = arg
    args, _, _ = _fo_args(kds)
    x, costo, _ = ajustar(residuos_fopdt, x0, LB_FO, UB_FO, args)
    return tuple(kds), x, costo


# ------------------------------------------------------------------ principal
def cargar_todo():
    return {rama: cargar(ruta) for rama, ruta in DATOS.items()}


DATOS_CARGADOS = cargar_todo()


def estimar_bilineal(pool, rama):
    t0 = time.time()
    resultados = pool.map(_bil_un_d, [(rama, int(kd)) for kd in GRILLA_D])
    kd, (x, costo, n) = min(resultados, key=lambda r: r[1][1])
    perfil = {round(k * TS, 1): c for k, (_, c, _) in sorted(resultados)}
    d = DATOS_CARGADOS[rama]
    rmse = np.sqrt(costo / n)
    rmse_T4 = float(np.sqrt(np.mean((simular_bil(x, d, kd, *tramos_utiles(d)[0])[:, 3]
                                     - d["T"][tramos_utiles(d)[0][0]:, 3])[d["valido"][tramos_utiles(d)[0][0]:]] ** 2)))
    en_cota = [nombre for nombre, v, lo, hi in zip(NOMBRES_BIL, x, LB_BIL, UB_BIL)
               if np.isclose(v, lo, rtol=1e-3, atol=1e-6) or np.isclose(v, hi, rtol=1e-3)]
    print(f"  {rama}: d = {kd * TS:.1f} s, RMSE T1–T4 = {rmse:.3f} °C, RMSE T4 = {rmse_T4:.3f} °C "
          f"({time.time() - t0:.0f} s)", flush=True)

    rng = np.random.default_rng(SEMILLA_BOOT)
    elecciones = [rng.integers(0, len(BLOQUES_S), len(BLOQUES_S)).tolist() for _ in range(N_BOOT)]
    t0 = time.time()
    boot = np.array(pool.map(_bil_boot, [(rama, kd, x, e) for e in elecciones]))
    lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
    print(f"  {rama}: bootstrap {N_BOOT} remuestreos ({time.time() - t0:.0f} s)", flush=True)
    corr_jac = correlacion_jacobiano(residuos_bil, x, (d, kd, tramos_utiles(d)))
    corr_boot = np.corrcoef(boot.T) if N_BOOT > 2 else None
    return {
        "retardo_s": round(kd * TS, 1),
        "parametros": dict(zip(NOMBRES_BIL, x.tolist())),
        "costo": costo, "n_residuos": n, "rmse_T1_T4": rmse, "rmse_T4_simulacion": rmse_T4,
        "en_cota": en_cota,
        "perfil_costo_por_retardo": perfil,
        "bootstrap": {"elecciones_de_bloques": elecciones,
                      "ic95": {k: [float(a), float(b)] for k, a, b in zip(NOMBRES_BIL, lo, hi)},
                      "correlacion": None if corr_boot is None else np.round(corr_boot, 3).tolist()},
        "correlacion_jacobiano": np.round(corr_jac, 3).tolist(),
        "orden_correlaciones": NOMBRES_BIL,
    }


def estimar_fopdt(pool):
    t0 = time.time()
    kds = [0] * 5
    args, uop, y4op = _fo_args(kds)
    x = min((ajustar(residuos_fopdt, x0, LB_FO, UB_FO, args) for x0 in INICIOS_FO), key=lambda r: r[1])[0]
    historial = []
    for pasada in range(5):
        cambio = False
        for j in range(5):
            cand = []
            for k in GRILLA_D:
                kk = list(kds)
                kk[j] = int(k)
                cand.append((kk, x))
            res = pool.map(_fo_un_candidato, cand)
            mejor = min(res, key=lambda r: r[2])
            if list(mejor[0]) != kds:
                cambio = True
            kds, x = list(mejor[0]), mejor[1]
            historial.append({"pasada": pasada + 1, "canal": NOMBRES_CANAL[j],
                              "retardos_s": [round(k * TS, 1) for k in kds], "costo": mejor[2]})
        if not cambio:
            break
    res = pool.map(_fo_un_candidato, [(kds, x0) for x0 in INICIOS_FO] + [(kds, x)])
    _, x, costo = min(res, key=lambda r: r[2])
    args, uop, y4op = _fo_args(kds)
    n = residuos_fopdt(x, *args).size
    en_cota = [nombre for nombre, v, lo, hi in zip(NOMBRES_FO, x, LB_FO, UB_FO)
               if np.isclose(v, lo, rtol=1e-3, atol=1e-6) or np.isclose(v, hi, rtol=1e-3)]
    print(f"  FOPDT-PRBS: retardos {[round(k * TS, 1) for k in kds]} s, RMSE T4 = {np.sqrt(costo / n):.3f} °C "
          f"({time.time() - t0:.0f} s)", flush=True)
    return {
        "retardos_s": dict(zip(NOMBRES_CANAL, [round(k * TS, 1) for k in kds])),
        "parametros": dict(zip(NOMBRES_FO, x.tolist())),
        "punto_operacion_IP": {"caudal_L_h": float(uop[0]), **{f"Q{i + 1}_kW": float(uop[i + 1]) for i in range(4)},
                               "T4_C": float(y4op)},
        "costo": costo, "n_residuos": n, "rmse_T4_simulacion": float(np.sqrt(costo / n)),
        "en_cota": en_cota, "busqueda_retardos": historial,
    }


NOMBRES_BIL = [f"C{i}_kJ_K" for i in range(1, 5)] + [f"g{i}" for i in range(1, 5)] + \
              [f"h{i}_W_K" for i in range(1, 5)]
NOMBRES_CANAL = ["caudal", "Q1", "Q2", "Q3", "Q4"]
NOMBRES_FO = ["K_caudal_C_por_L_h"] + [f"K_Q{i}_C_por_kW" for i in range(1, 5)] + \
             [f"tau_{c}_s" for c in NOMBRES_CANAL]


def main():
    salida = RAIZ / "campana" / "modelos" / ("estimacion_rapida.json" if RAPIDO else "estimacion.json")
    salida.parent.mkdir(exist_ok=True)
    print(f"Estimación {'RÁPIDA (prueba)' if RAPIDO else 'completa'}: {len(GRILLA_D)} retardos, "
          f"{N_INICIOS} inicios, {N_BOOT} remuestreos")
    resultado = {
        "P5": "v1.8", "rapido": RAPIDO,
        "script_sha256": sha256(__file__),
        "datos": {r: {"archivo": p.name, "sha256": sha256(p), "muestras_crudas": DATOS_CARGADOS[r]["n_crudas"],
                      "puntos_grilla_utiles": int(DATOS_CARGADOS[r]["valido"][int(round(T_UTIL / TS)):].sum())}
                  for r, p in DATOS.items()},
        "desfases_P13": {"b_C": DESFASE.round(4).tolist(), "DE_entre_ventanas_C": DESFASE_DE.round(4).tolist(),
                         "por_ventana_C": DESFASE_VENTANAS.round(4).tolist(),
                         "archivos_NL": {p.name: sha256(p) for p in NL}},
        "configuracion": {"Ts_s": TS, "rho_kg_L": RHO, "cp_J_kgK": CP, "grilla_retardo_s": [round(k * TS, 1) for k in GRILLA_D],
                          "n_inicios": N_INICIOS, "n_boot": N_BOOT, "bloques_s": BLOQUES_S,
                          "semillas": {"inicios": SEMILLA_INICIOS, "bootstrap": SEMILLA_BOOT},
                          "cotas_bilineal": {k: [a, b] for k, a, b in zip(NOMBRES_BIL, LB_BIL.tolist(), UB_BIL.tolist())},
                          "cotas_fopdt": {k: [a, b] for k, a, b in zip(NOMBRES_FO, LB_FO.tolist(), UB_FO.tolist())}},
    }
    with Pool() as pool:
        resultado["bilineal_suave"] = estimar_bilineal(pool, "IS")
        resultado["bilineal_prbs"] = estimar_bilineal(pool, "IP")
        resultado["fopdt_prbs"] = estimar_fopdt(pool)
    salida.write_text(json.dumps(resultado, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"Guardado en {salida}")


if __name__ == "__main__":
    main()
