#!/usr/bin/env python3
"""Extrae los partidos de un equipo de un PDF de calendario de la federación (fvbcv).

Uso:
  python3 extraer_partidos.py ARCHIVO.pdf "NOU VOLEI ALZIRA"

Necesita la herramienta pdftotext (poppler-utils). Imprime JSON con los partidos
del equipo cuyo nombre dentro del PDF coincide con el indicado.
"""
import json
import re
import subprocess
import sys
from datetime import datetime

FILA = re.compile(r"^\s*(\d+)\s+(\d{2}/\d{2}/\d{4})\s+(\d{1,2}:\d{2})\s+(.*)$")
RES = re.compile(r"^(\d+)\s*-\s*(\d+)(?:\s*\(([^)]*)\))?$")


def texto_pdf(ruta):
    salida = subprocess.run(["pdftotext", "-layout", ruta, "-"],
                            check=True, capture_output=True, text=True)
    return salida.stdout


def normalizar(nombre):
    return re.sub(r"\s+", " ", nombre).strip().upper()


def extraer(ruta, nombre_en_pdf):
    objetivo = normalizar(nombre_en_pdf)
    partidos = []
    for linea in texto_pdf(ruta).splitlines():
        m = FILA.match(linea)
        if not m:
            continue
        jornada, fecha, hora, resto = m.groups()
        # Columnas separadas por dos o más espacios: LOCAL | RES | VISITANTE | PABELLÓN
        cols = [c.strip() for c in re.split(r"\s{2,}", resto) if c.strip()]
        if len(cols) < 4:
            continue
        local, res_txt, visitante, pabellon = cols[0], cols[1], cols[2], " ".join(cols[3:])
        if "DESCANSA" in (normalizar(local), normalizar(visitante)):
            continue
        if objetivo not in (normalizar(local), normalizar(visitante)):
            continue
        casa = normalizar(local) == objetivo
        r = RES.match(res_txt.strip())
        if r:
            res = {"l": int(r.group(1)), "v": int(r.group(2))}
            sets = [s.strip() for s in (r.group(3) or "").split("/") if s.strip()]
        else:
            res, sets = None, []
        partidos.append({
            "jornada": jornada,
            "fecha": datetime.strptime(fecha, "%d/%m/%Y").strftime("%Y-%m-%d"),
            "hora": hora,
            "local": local,
            "visitante": visitante,
            "casa": casa,
            "rival": visitante if casa else local,
            "res": res,
            "sets": sets,
            "campo": pabellon,
        })
    partidos.sort(key=lambda p: (p["fecha"], p["hora"]))
    return partidos


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    print(json.dumps(extraer(sys.argv[1], sys.argv[2]), ensure_ascii=False, indent=2))
