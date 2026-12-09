"""Claim C3 (exploratorio) de P5 v1.11 §5.4: solapamiento de los intervalos al 95 % de los C_i entre ramas.

Uso: python evaluar_c3.py

Lee los intervalos bootstrap (200 remuestreos por bloques, percentiles 2.5–97.5, §5.0) de los modelos congelados
el 2026-12-03 (`campana/modelos/estimacion.json`), verifica su SHA-256 y aplica la regla de §5.4:
sostenido si los intervalos de los C_i de ambas ramas se solapan; no sostenido si no se solapan.
Se evalúa cada C_i (i = 1…4); el resultado se informa por parámetro y en conjunto. No lee datos de validación.
"""
import hashlib
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MODELOS = RAIZ / "campana" / "modelos" / "estimacion.json"
SHA_CONGELADO = "d0299c0468419bb24e9c5f2a135acae4436cde4e1c6dd58e79c5901d3e83612b"


def main():
    sha = hashlib.sha256(MODELOS.read_bytes()).hexdigest()
    assert sha == SHA_CONGELADO, "estimacion.json no coincide con el congelado el 2026-12-03"
    m = json.loads(MODELOS.read_text(encoding="utf-8"))
    res = {"P5": "v1.11 §5.4", "modelos_sha256": sha,
           "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "parametros": {}}
    for i in range(1, 5):
        k = f"C{i}_kJ_K"
        s, p = m["bilineal_suave"], m["bilineal_prbs"]
        a, b = s["bootstrap"]["ic95"][k], p["bootstrap"]["ic95"][k]
        lo, hi = max(a[0], b[0]), min(a[1], b[1])
        res["parametros"][k] = {"suave": {"estimado": s["parametros"][k], "ic95": a},
                                "prbs": {"estimado": p["parametros"][k], "ic95": b},
                                "solapamiento": [lo, hi] if lo <= hi else None, "se_solapan": lo <= hi}
        print(f"  {k}: suave {s['parametros'][k]:.2f} [{a[0]:.2f}, {a[1]:.2f}]  prbs {p['parametros'][k]:.2f} "
              f"[{b[0]:.2f}, {b[1]:.2f}]  -> {'se solapan' if lo <= hi else 'NO se solapan'}")
    todos = all(v["se_solapan"] for v in res["parametros"].values())
    res["C3"] = "sostenido" if todos else "no sostenido"
    print("C3:", res["C3"])
    salida = RAIZ / "campana" / "resultados" / "c3.json"
    salida.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"Guardado en {salida}")


if __name__ == "__main__":
    main()
