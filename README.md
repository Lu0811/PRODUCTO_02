# PROYECTO ETL - SISTEMA DE CARGA DE DATOS

## Estructura del proyecto

```
PROYECTO_2/
├── config.json              # Configuración principal
├── crear_tablas.sql         # Script para crear tablas en BD
├── install_deps.sh          # Script para instalar dependencias
├── requirements.txt         # Dependencias Python
├── FORMATOS/               # Carpeta con archivos CSV a procesar
│   ├── Meta Presupuestal.csv
│   ├── Inversiones_no_previstas.csv
│   └── Reporte_*.csv
└── SCRIPTS/                # Scripts ETL
    ├── orquestador.py      # Script principal que ejecuta todo
    ├── etl_meta_presupuestal.py
    ├── etl_inversiones_no_previstas.py
    └── etl_reporte.py
```

## Cómo usar

1. **Configurar base de datos**: Ejecutar `crear_tablas.sql`
2. **Instalar dependencias**: `./install_deps.sh`
3. **Ejecutar ETL**: `cd SCRIPTS && python orquestador.py`

## Configuración

Editar `config.json` para cambiar:
- Conexión a base de datos
- Rutas de archivos
- Configuración de tablas