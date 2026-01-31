# etl_inversiones_no_previstas.py
import csv
import re
from datetime import datetime


def _encontrar_fecha_descarga(ruta_archivo):
    """
    Busca una fecha dd/mm/YYYY en las primeras líneas.
    Si no encuentra, usa fecha actual.
    """
    with open(ruta_archivo, "r", encoding="utf-8-sig", newline="") as f:
        for _ in range(10):
            linea = f.readline()
            if not linea:
                break
            m = re.search(r"\b(\d{2}/\d{2}/\d{4})\b", linea)
            if m:
                try:
                    return datetime.strptime(m.group(1), "%d/%m/%Y").date()
                except ValueError:
                    pass
    return datetime.now().date()


def procesar(config, h):
    """
    Procesa el CSV de Inversiones No Previstas y retorna (datos, anio).
    - NO tiene main
    - NO usa utils
    - Todo helper viene en h (dict)
    """
    archivo_csv = h["obtener_ruta_archivo"](config, config["tablas"]["INVERSIONES_NO_PREVISTAS"]["archivo"])
    h["validar_archivo_existe"](archivo_csv)

    fecha_descarga = _encontrar_fecha_descarga(archivo_csv)
    fecha_carga = datetime.now()
    anio = fecha_descarga.year

    datos = []
    with open(archivo_csv, "r", encoding="utf-8-sig", newline="") as f:
        lector = csv.reader(f, delimiter=",")

        for fila in lector:
            if not fila or all(str(c).strip() == "" for c in fila):
                continue

            primer_campo = str(fila[0]).strip()
            if not primer_campo.isdigit():
                continue

            # Estructura: [fecha_descarga, fecha_carga, anio, codigo]
            datos.append([fecha_descarga, fecha_carga, anio, primer_campo])

    return datos, anio
