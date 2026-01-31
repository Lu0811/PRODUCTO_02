# etl_reporte.py
import os
import csv
import re
from datetime import datetime


def _encontrar_archivo_reporte(config, h):
    """
    Encuentra el archivo que empiece con 'Reporte_' dentro de la carpeta configurada.
    """
    base_dir = h["obtener_base_dir"](config)
    carpeta = base_dir / config["ruta_archivos"]

    for nombre in os.listdir(carpeta):
        if nombre.startswith("Reporte_") and nombre.lower().endswith(".csv"):
            return carpeta / nombre

    raise FileNotFoundError("No se encontró ningún archivo que empiece con 'Reporte_' en la carpeta de datos.")


def _extraer_fecha_descarga(ruta_archivo):
    """
    Lee primeras líneas y busca fecha dd/mm/YYYY.
    """
    with open(ruta_archivo, "r", encoding="utf-8-sig", newline="") as f:
        for _ in range(10):
            linea = f.readline()
            if not linea:
                break
            if "fecha" in linea.lower():
                m = re.search(r"\b(\d{2}/\d{2}/\d{4})\b", linea)
                if m:
                    try:
                        return datetime.strptime(m.group(1), "%d/%m/%Y").date()
                    except ValueError:
                        pass
    return datetime.now().date()


def procesar(config, h):
    """
    Procesa el Reporte_*.csv y retorna (datos, anio).
    - NO tiene main
    - NO usa utils
    - Todo helper viene en h (dict)
    """
    archivo_reporte = _encontrar_archivo_reporte(config, h)
    h["validar_archivo_existe"](archivo_reporte)

    fecha_descarga = _extraer_fecha_descarga(archivo_reporte)
    fecha_carga = datetime.now()
    anio = fecha_descarga.year

    datos = []
    with open(archivo_reporte, "r", encoding="utf-8-sig", newline="") as f:
        # Saltar 6 líneas de metadata
        for _ in range(6):
            next(f, None)

        lector = csv.DictReader(f)

        for fila in lector:
            if not fila or not any((v or "").strip() for v in fila.values()):
                continue

            cui = (fila.get("CUI") or "").strip()
            if not cui:
                continue

            # Buscar la columna PMI correcta para el año dinámicamente
            pmi_value = None
            
            # Primero buscar la columna PMI específica para el año extraído
            pmi_column_anio = f"PMI {anio}"
            if pmi_column_anio in fila:
                pmi_value = h["limpiar_numero"](fila.get(pmi_column_anio))
            else:
                # Si no existe, buscar cualquier columna que empiece con "PMI " + año
                pmi_columns = [col for col in fila.keys() if col and col.upper().startswith("PMI ") and anio in col]
                if pmi_columns:
                    pmi_value = h["limpiar_numero"](fila.get(pmi_columns[0]))
                else:
                    # Como último recurso, buscar columna "PMI" genérica
                    pmi_value = h["limpiar_numero"](fila.get("PMI"))

            registro = [
                fecha_descarga, fecha_carga, anio, cui,
                (fila.get("UNIDAD EJECUTORA DE INVERSIONES") or "").strip(),
                (fila.get("TIPO INVERSION") or "").strip(),
                h["limpiar_numero"](fila.get("AVANCE FINANCIERO ACUMULADO")),
                pmi_value,
                (fila.get("F12B") or "").strip(),
                h["convertir_timestamp"](fila.get("ULTIMA ACTUALIZACION F12B")),
                h["limpiar_numero"](fila.get("AVANCE DE EJECUCION DE LA INVERSION (%)")),
                h["convertir_timestamp"](fila.get("ULTIMA DECLARACION DEL AVANCE DE EJECUCION")),
                h["convertir_fecha"](fila.get("FECHA DE SITUACION")),
                (fila.get("F9") or "").strip(),
                h["limpiar_numero"](fila.get("PROGRAMACION ENERO")),
                h["limpiar_numero"](fila.get("PROGRAMACION FEBRERO")),
                h["limpiar_numero"](fila.get("PROGRAMACION MARZO")),
                h["limpiar_numero"](fila.get("PROGRAMACION ABRIL")),
                h["limpiar_numero"](fila.get("PROGRAMACION MAYO")),
                h["limpiar_numero"](fila.get("PROGRAMACION JUNIO")),
                h["limpiar_numero"](fila.get("PROGRAMACION JULIO")),
                h["limpiar_numero"](fila.get("PROGRAMACION AGOSTO")),
                h["limpiar_numero"](fila.get("PROGRAMACION SETIEMBRE")),
                h["limpiar_numero"](fila.get("PROGRAMACION OCTUBRE")),
                h["limpiar_numero"](fila.get("PROGRAMACION NOVIEMBRE")),
                h["limpiar_numero"](fila.get("PROGRAMACION DICIEMBRE")),
                h["limpiar_numero"](fila.get("AVANCE FISICO DE LA INVERSION (%)")),
                (fila.get("SITUACION GENERAL") or "").strip(),
                (fila.get("TIPO F9") or "").strip(),
                h["convertir_timestamp"](fila.get("FECHA REGISTRO F9")),
                h["limpiar_numero"](fila.get("COSTO ACTUALIZADO")),
                h["convertir_timestamp"](fila.get("FECHA ACT. PROGRAM. FINANC. MENSUAL")),
            ]
            
            datos.append(registro)
    
    return datos, anio
