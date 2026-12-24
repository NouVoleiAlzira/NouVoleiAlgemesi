#!/usr/bin/env python3
"""Descarga los PDF de la federación de cada equipo y genera datos.json.

Lee equipos.json (raíz del repositorio). Solo actualiza a la hora elegida ("hora",
hora de Madrid) y una vez al día; con FORZAR=1 lo hace siempre.
"""
import json
import os
import re
import sys
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).parent))
from extraer_partidos import clasificacion, lineas_de, partidos, titulo_liga, todos_partidos  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
AHORA = datetime.now(ZoneInfo("Europe/Madrid"))


def slug(texto):
    return re.sub(r"[^a-zA-Z0-9]+", "-", texto.lower()).strip("-") or "equipo"


def bajar(url, destino):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (partidos club)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        datos = r.read()
    if not datos.startswith(b"%PDF-"):
        raise ValueError("la dirección no devuelve un PDF")
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(datos)
    return destino


def main():
    # La carpeta siempre existe, para que el paso de guardar en GitHub no falle si ningún PDF se descarga
    (RAIZ / "Calendarios").mkdir(exist_ok=True)
    (RAIZ / "Calendarios" / ".gitkeep").touch()
    conf = json.loads((RAIZ / "equipos.json").read_text(encoding="utf-8"))
    datos_path = RAIZ / "datos.json"
    previo = json.loads(datos_path.read_text(encoding="utf-8")) if datos_path.exists() else {}
    forzar = os.environ.get("FORZAR") == "1"

    if not forzar:
        if AHORA.hour != int(conf.get("hora", 8)):
            print(f"Hora {AHORA.hour}:00, programada a las {conf.get('hora', 8)}:00. Nada que hacer.")
            return
        if previo.get("dia") == AHORA.strftime("%Y-%m-%d"):
            print("Ya se actualizó hoy.")
            return

    equipos_out, avisos = [], []
    for eq in conf.get("equipos", []):
        nombre, nombre_pdf, url = eq.get("nombre", ""), eq.get("nombrePdf", ""), eq.get("pdfUrl", "")
        if not (nombre and nombre_pdf and url):
            avisos.append(f"{nombre or '(sin nombre)'}: faltan datos en equipos.json")
            continue
        try:
            pdf = bajar(url, RAIZ / "Calendarios" / f"{slug(nombre)}.pdf")
            ls = lineas_de(str(pdf))
            pts = partidos(ls, nombre_pdf)
            clas = clasificacion(ls, nombre_pdf)
            liga = {"titulo": titulo_liga(ls), "partidos": todos_partidos(ls)}
            if not pts and not clas:
                avisos.append(f"{nombre}: no se encuentra «{nombre_pdf}» en el PDF")
            equipos_out.append({
                "id": slug(nombre + "-" + eq.get("categoria", "")),
                "nombre": nombre,
                "nombrePdf": nombre_pdf,
                "categoria": eq.get("categoria", ""),
                "partidos": pts,
                "clasificacion": clas,
                "liga": liga,
            })
            print(f"{nombre}: {len(pts)} partidos")
        except Exception as e:  # un equipo que falla no para a los demás
            avisos.append(f"{nombre}: {e}")
            print(f"ERROR {nombre}: {e}", file=sys.stderr)

    salida = {
        "club": conf.get("club", ""),
        "actualizado": datetime.now().astimezone().isoformat(timespec="minutes"),
        "dia": AHORA.strftime("%Y-%m-%d"),
        "avisos": avisos,
        "equipos": equipos_out,
    }
    datos_path.write_text(json.dumps(salida, ensure_ascii=False, indent=2), encoding="utf-8")
    print("datos.json actualizado.")


if __name__ == "__main__":
    main()
