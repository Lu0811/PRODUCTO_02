# orquestador.py
import os
import sys
import json
from pathlib import Path
from datetime import datetime

import psycopg2

from etl_meta_presupuestal import procesar as procesar_meta
from etl_inversiones_no_previstas import procesar as procesar_inp
from etl_reporte import procesar as procesar_reporte


# =========================
# Helpers comunes (único lugar)
# =========================
def obtener_base_dir(config=None):
    """
    Base dir del proyecto (asume que config.json está en el root).
    Si ejecutas desde SCRIPTS/, sube un nivel.
    """
    base_dir = Path.cwd()
    if base_dir.name.upper() == "SCRIPTS":
        base_dir = base_dir.parent
    return base_dir


def cargar_configuracion():
    base_dir = obtener_base_dir()
    config_path = base_dir / "config.json"
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def conectar_base_datos(config):
    return psycopg2.connect(**config["base_datos"])


def log_proceso(mensaje, tipo="INFO"):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    pref = {"INFO": "INFO", "SUCCESS": "SUCCESS", "WARNING": "WARNING", "ERROR": "ERROR"}.get(tipo, "")
    print(f"[{ts}] {pref} {mensaje}")


def validar_archivo_existe(ruta_archivo):
    if not Path(ruta_archivo).exists():
        raise FileNotFoundError(f"No se encontró el archivo requerido: {ruta_archivo}")


def obtener_ruta_archivo(config, nombre_archivo):
    base_dir = obtener_base_dir(config)
    return base_dir / config["ruta_archivos"] / nombre_archivo


def limpiar_numero(valor):
    if valor is None:
        return None
    s = str(valor).strip()
    if s == "" or s == "-":
        return None
    s = s.replace(",", "").replace(" ", "")
    try:
        return float(s)
    except ValueError:
        return None


def convertir_fecha(fecha_str):
    if not fecha_str:
        return None
    s = str(fecha_str).strip()
    if s == "":
        return None
    try:
        return datetime.strptime(s, "%d/%m/%Y").date()
    except ValueError:
        return None


def convertir_timestamp(valor):
    if valor is None:
        return None
    s = str(valor).strip()
    if s == "":
        return None

    formatos = ["%d/%m/%Y %H:%M:%S", "%d/%m/%Y"]
    for fmt in formatos:
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            pass
    return None


def ejecutar_etl(nombre_tabla, config, procesador):
    """
    Runner genérico:
    - llama procesador(config, helpers)
    - borra por ANIO
    - inserta usando sql_insert del config
    """
    helpers = {
        "obtener_base_dir": obtener_base_dir,
        "obtener_ruta_archivo": obtener_ruta_archivo,
        "validar_archivo_existe": validar_archivo_existe,
        "limpiar_numero": limpiar_numero,
        "convertir_fecha": convertir_fecha,
        "convertir_timestamp": convertir_timestamp,
        "log_proceso": log_proceso,
    }

    log_proceso(f"=== ETL {nombre_tabla} ===")

    conn = conectar_base_datos(config)
    cur = conn.cursor()

    try:
        datos, anio = procesador(config, helpers)

        if not datos:
            log_proceso("No se encontraron datos válidos", "WARNING")
            return

        # borrar por año
        cur.execute(f'DELETE FROM "{nombre_tabla}" WHERE "ANIO" = %s', (anio,))
        eliminados = cur.rowcount
        log_proceso(f"Eliminados {eliminados} registros del año {anio}")

        sql = config["tablas"][nombre_tabla]["sql_insert"]
        cur.executemany(sql, datos)
        conn.commit()

        log_proceso(f"Insertados {len(datos)} registros en {nombre_tabla}", "SUCCESS")

    except Exception as e:
        conn.rollback()
        log_proceso(f"Error: {e}", "ERROR")
        raise
    finally:
        cur.close()
        conn.close()


def main():
    print("=== ORQUESTADOR ETL ===")

    # (Opcional) fuerza a ejecutar desde el folder donde está este archivo
    script_dir = Path(__file__).parent.absolute()
    os.chdir(script_dir)

    config = cargar_configuracion()

    procesos = [
        ("META_PRESUPUESTAL", procesar_meta),
        ("INVERSIONES_NO_PREVISTAS", procesar_inp),
        ("REPORTE_INVERSIONES", procesar_reporte),
    ]

    for tabla, proc in procesos:
        print("\n" + "=" * 60)
        print(f"Ejecutando ETL: {tabla}")
        print("=" * 60)

        try:
            ejecutar_etl(tabla, config, proc)
            print(f" {tabla} - COMPLETADO")
        except FileNotFoundError as e:
            print(f" {tabla} - ARCHIVO NO ENCONTRADO: {e}")
            print("Continuando con el siguiente proceso...")
            continue
        except Exception as e:
            print(f" {tabla} - ERROR: {e}")
            sys.exit(1)

    print("\n" + "=" * 60)
    print(" ORQUESTACIÓN COMPLETADA")
    print("=" * 60)


if __name__ == "__main__":
    main()
