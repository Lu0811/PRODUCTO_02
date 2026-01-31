# etl_meta_presupuestal.py
import csv
from datetime import datetime


def procesar(config, h):
    """
    Procesa el CSV de Meta Presupuestal y retorna (datos, anio).
    - NO tiene main
    - NO usa utils
    - Todo helper viene en h (dict)
    """
    archivo_csv = h["obtener_ruta_archivo"](config, config["tablas"]["META_PRESUPUESTAL"]["archivo"])
    h["validar_archivo_existe"](archivo_csv)

    datos = []
    fecha_carga = datetime.now()

    with open(archivo_csv, "r", encoding="utf-8-sig", newline="") as f:
        lector = csv.reader(f)
        next(lector, None)  # cabecera

        for fila in lector:
            if not fila or all(str(c).strip() == "" for c in fila) or len(fila) < 22:
                continue

            codigo_proyecto = str(fila[5]).strip()
            if not codigo_proyecto:
                continue

            proyecciones = [h["limpiar_numero"](fila[i]) for i in range(10, 22)]
            fecha_actualizacion = h["convertir_fecha"](fila[-1])
            if not fecha_actualizacion:
                continue

            anio = fecha_actualizacion.year + 1
            datos.append([fecha_carga, anio, codigo_proyecto] + proyecciones + [fecha_actualizacion])

    anio_final = datos[0][1] if datos else datetime.now().year
    return datos, anio_final
