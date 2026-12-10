"""Máscaras D–J y L de la extensión (P5-X v1.1, congelada el 2026-12-10) y sorteo del orden de las corridas.

Uso: python generar_mascaras_extension.py

Reutiliza sin cambios el procedimiento de `generar_senales.py` (funciones `mascara`, `filas_mascara`,
`verificar_mascara`, `escribir`): permanencias de 300–900 s por colector, colectores independientes,
al menos 6 transiciones por colector en 6000 s y 10 s mínimos entre transiciones de colectores distintos.
Antes de generar, comprueba que el procedimiento reproduce byte a byte `mascara_B.csv` y `mascara_C.csv`.

Semillas (P5-X §3): SEMILLA_BASE + 10 a + 17 para D, E, F, G, H, I, J y L; orden de las corridas con SEMILLA_BASE + 30.
Salida: campana/senales/mascara_{D..J,L}.csv y campana/senales/manifiesto_extension.json (hashes, verificaciones,
propiedades de cada máscara y orden sorteado). No sobrescribe archivos existentes.
"""
import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generar_senales as gs  # noqa: E402  (procedimiento del Estudio 1, sin cambios)

SEN = gs.SALIDA
NOMBRES = "DEFGHIJL"   # sin K: mascara_K.csv es la del chequeo diario de corriente (P5-X v1.1)
SEMILLAS = {k: gs.SEMILLA_BASE + 10 + i for i, k in enumerate(NOMBRES)}
SEMILLA_ORDEN = gs.SEMILLA_BASE + 30


def sha(ruta):
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()


def tabla(nombre_semilla):
    iniciales, cambios = gs.mascara(random.Random(nombre_semilla), gs.DURACION)
    return iniciales, cambios, gs.filas_mascara(iniciales, cambios, gs.DURACION)


def propiedades(filas):
    m = np.array(filas)
    t = np.arange(0, gs.DURACION, 1.0)
    estado = np.array([m[np.searchsorted(m[:, 0], x, side="right") - 1, 1:5] for x in t])
    n = estado.sum(1)
    return {"fraccion_4_encendidas": round(float(np.mean(n == 4)), 4),
            "fraccion_0_encendidas": round(float(np.mean(n == 0)), 4),
            "media_encendidas": round(float(n.mean()), 4),
            "fraccion_encendida_por_colector": [round(float(x), 4) for x in estado.mean(0)]}


def main():
    # 1) El procedimiento reproduce las máscaras de validación del Estudio 1
    for k in "BC":
        _, _, filas = tabla(gs.SEMILLAS[k])
        tmp = SEN / f"_verificacion_{k}.csv"
        gs.SALIDA, original = SEN, gs.SALIDA
        h = gs.escribir(tmp.name, ["t", "p1", "p2", "p3", "p4"], filas)
        tmp.unlink()
        assert h == sha(SEN / f"mascara_{k}.csv"), f"el procedimiento no reproduce mascara_{k}.csv"
    print("Procedimiento verificado: reproduce mascara_B.csv y mascara_C.csv byte a byte")

    manifiesto = {"P5X": "v1.1", "semilla_base": gs.SEMILLA_BASE, "semillas": SEMILLAS,
                  "semilla_orden": SEMILLA_ORDEN, "archivos": {}, "verificaciones": {}, "propiedades": {}}
    generadas = {}
    for k in NOMBRES:
        destino = SEN / f"mascara_{k}.csv"
        assert not destino.exists(), f"{destino.name} ya existe: no se sobrescribe"
        iniciales, cambios, filas = tabla(SEMILLAS[k])
        manifiesto["verificaciones"][f"mascara_{k}"] = gs.verificar_mascara(iniciales, cambios, filas, gs.DURACION)
        manifiesto["propiedades"][f"mascara_{k}"] = propiedades(filas)
        manifiesto["archivos"][destino.name] = gs.escribir(destino.name, ["t", "p1", "p2", "p3", "p4"], filas)
        generadas[k] = cambios
    previas = {k: gs.mascara(random.Random(gs.SEMILLAS[k]), gs.DURACION)[1] for k in "ABC"}
    todas = list(generadas.values()) + list(previas.values())
    assert len({json.dumps(c) for c in todas}) == len(todas), "máscaras repetidas"
    for k in "ABC":
        manifiesto["propiedades"][f"mascara_{k}"] = propiedades(gs.filas_mascara(
            *gs.mascara(random.Random(gs.SEMILLAS[k]), gs.DURACION), gs.DURACION))

    # 2) Sorteo del orden de las corridas: 3 + 3 + 2 por día
    orden = [f"V{k}" for k in NOMBRES]
    random.Random(SEMILLA_ORDEN).shuffle(orden)
    manifiesto["orden_corridas"] = {"dia_1": orden[:3], "dia_2": orden[3:6], "dia_3": orden[6:]}
    salida = SEN / "manifiesto_extension.json"
    assert not salida.exists(), "manifiesto_extension.json ya existe"
    salida.write_text(json.dumps(manifiesto, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in manifiesto.items() if k in ("orden_corridas", "propiedades")},
                     indent=1, ensure_ascii=False))
    print(json.dumps(manifiesto["verificaciones"], ensure_ascii=False))


if __name__ == "__main__":
    main()
