#!/bin/bash

# Script simple para instalar dependencias

echo "📦 Instalando psycopg2-binary..."
pip install psycopg2-binary

echo "✅ ¡Listo! Dependencias instaladas."
echo ""
echo "Ahora puedes ejecutar:"
echo "python SCRIPTS/etl_meta_presupuestal.py"