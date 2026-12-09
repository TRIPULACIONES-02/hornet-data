# hornet-data — Data Science

Datos sintéticos, EDA y modelo ML para la captación de leads de Hornet Security.

## Estructura

`
data/
  raw/          # datos originales (no versionados)
  synthetic/    # datos sintéticos generados
  processed/    # datos transformados listos para ML
notebooks/      # exploración y experimentos
src/
  data_generation/  # scripts de generación de datos sintéticos
  eda/              # análisis exploratorio
  ml/               # modelo de predicción de leads
  api/              # endpoint que consume Full Stack
`

## Setup

`ash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
`

## Workflow

1. Generar datos sintéticos (src/data_generation/)
2. EDA (
otebooks/ + src/eda/)
3. Entrenar modelo (src/ml/)
4. Exponer predicciones vía API (src/api/)

## PRs

Todas las PRs requieren revisión del equipo **ciberseguridad** antes de merge.
