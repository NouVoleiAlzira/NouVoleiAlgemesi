#!/usr/bin/env python3
"""Lee un PDF de calendario de la federación (fvbcv): partidos y clasificación de un equipo.

Uso como programa:
  python3 extraer_partidos.py ARCHIVO.pdf "NOU VOLEI ALZIRA"
Necesita pdftotext (poppler-utils).
"""
import json
import re
import subprocess
import sys
from datetime import datetime

FILA_PARTIDO = re.compile(r"^\s*(\d+)\s+(\d{2}/\d{2}/\d{4})\s+(\d{1,2}:\d{2})\s+(.*)$")
RESULTADO = re.compile(r"^(\d+)\s*-\s*(\d+)(?:\s*\(([^)]*)\))?$")
FILA_CLASIF = re.compile(r"^\s*(\d+)\s+(.+?)\s{2,}((?:\d+\s+){10}\d+)\s*$")


def texto_pdf(ruta):
    r = subprocess.run(["pdftotext", "-layout", ruta, "-"], check=True, capture_output=True, text=True)
    return r.stdout


def norm(nombre):
    return re.sub(r"\s+", " ", nombre).strip().upper()


def partidos(lineas, nombre_pdf):
    objetivo = norm(nombre_pdf)
    lista = []
    for linea in lineas:
        m = FILA_PARTIDO.match(linea)
        if not m:
            continue
        jornada, fecha, hora, resto = m.groups()
        cols = [c.strip() for c in re.split(r"\s{2,}", resto) if c.strip()]
        if len(cols) < 4:
            continue
        local, res_txt, visitante, pabellon = cols[0], cols[1], cols[2], " ".join(cols[3:])
        if "DESCANSA" in (norm(local), norm(visitante)):
            continue
        if objetivo not in (norm(local), norm(visitante)):
            continue
        casa = norm(local) == objetivo
        r = RESULTADO.match(res_txt)
        res = {"l": int(r.group(1)), "v": int(r.group(2))} if r else None
        sets = [s.strip() for s in (r.group(3) or "").split("/") if s.strip()] if r else []
        lista.append({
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
    lista.sort(key=lambda p: (p["fecha"], p["hora"]))
    return lista


def clasificacion(lineas, nombre_pdf):
    objetivo = norm(nombre_pdf)
    filas, vistos, dentro = [], set(), False
    for linea in lineas:
        if "CLASIFICACION" in linea:
            dentro = True
            continue
        if not dentro:
            continue
        if "fvbcv.com" in linea and filas:
            break   # pie de página: la tabla ha terminado
        m = FILA_CLASIF.match(linea)
        if not m or "DESCANSA" in linea:
            continue
        pos, nombre, nums = m.group(1), norm(m.group(2)), m.group(3).split()
        if nombre in vistos:
            continue
        vistos.add(nombre)
        pj, pg3, pg2, pp1, pp0, sa, sf, sc, pf, pc, pts = map(int, nums)
        filas.append({"pos": int(pos), "nombre": nombre, "pj": pj, "pg3": pg3, "pg2": pg2,
                      "pp1": pp1, "pp0": pp0, "pts": pts, "propio": nombre == objetivo})
    filas.sort(key=lambda f: f["pos"])
    return {"filas": filas} if filas else None


def lineas_de(ruta):
    return texto_pdf(ruta).splitlines()


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    ls = lineas_de(sys.argv[1])
    print(json.dumps({"partidos": partidos(ls, sys.argv[2]), "clasificacion": clasificacion(ls, sys.argv[2])},
                     ensure_ascii=False, indent=2))
