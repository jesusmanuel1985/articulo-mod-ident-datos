"""Pasa a CSV las lecturas de los medidores DIN de las corridas K r3–r11 (transcripciones de voz o escritas).

Uso: python transcribir_din_k.py

Entrada: datos_campana/crudos/prueba K replica <n>, <fecha>.txt (texto libre: «221 voltios, 9.53 amperios,
1.6 kilovatios» o «225 V / 9.54 A / 1.6 kW»). Las repeticiones dictadas («Repito: …») se descartan. Cada archivo
debe dar exactamente 8 lecturas, en el orden del protocolo de K: R1, R2, R3 y R4 solas; luego R1–R4 con las 4
encendidas. Salida: datos_campana/k_lecturas_din.csv, con el SHA-256 del archivo de origen en cada fila.
"""
import csv
import hashlib
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CRUDOS = RAIZ / "datos_campana" / "crudos"
SALIDA = RAIZ / "datos_campana" / "k_lecturas_din.csv"


def lecturas(texto):
    texto = re.sub(r"Repito:[^\n>]*?(kilovatios|voltios)\.", "", texto)
    V = re.findall(r"(\d{3})\s*(?:voltios|V\b)", texto)
    A = re.findall(r"(\d+(?:\.\d+)?)\s*(?:amperios|A\b)", texto)
    W = re.findall(r"(\d+(?:\.\d+)?)\s*(?:kilovatios|kW\b)", texto)
    assert len(V) == len(A) == len(W) == 8, (len(V), len(A), len(W))
    return list(zip(V, A, W))


def main():
    filas = []
    for n in range(3, 12):
        f = next(CRUDOS.glob(f"prueba K replica {n},*.txt"))
        sha = hashlib.sha256(f.read_bytes()).hexdigest()
        for j, (v, a, w) in enumerate(lecturas(f.read_text(encoding="utf-8"))):
            filas.append({"replica": n, "etapa": "sola" if j < 4 else "las4", "resistencia": j % 4 + 1,
                          "V": int(v), "A": float(a), "kW": float(w), "archivo": f.name, "sha256_archivo": sha})
    with SALIDA.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    print(f"{len(filas)} lecturas -> {SALIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
