# Hornet Lead Score API

## 1. Descripción

API REST desarrollada con **FastAPI** que permite obtener predicciones de Lead Scoring a partir de las características de una empresa.

Utiliza un modelo de Machine Learning entrenado y serializado en formato `.pkl`:

- **Modelo:** `HistGradientBoostingRegressor`.
- **Formato:** Pipeline de Scikit-learn.
- **Número de variables de entrada:** 26.
- **Validación de datos:** Pydantic.
- **Servidor:** Uvicorn.

La API carga el modelo automáticamente al arrancar.

### Trazabilidad del modelo

- **Notebook de referencia:** `notebooks/ml/modelo_lead_score.ipynb`.
- **Algoritmo seleccionado:** `HistGradientBoostingRegressor`.
- **Versión de scikit-learn utilizada en la serialización:** `1.9.1`.
- **Variable objetivo:** `y_lead_score`.
- **Escala del Lead Score:** 0–100.
- **Datos de entrenamiento:** dataset sintético.

Los archivos `ml_api/models/modelo_lead_score.pkl` y
`notebooks/ml/modelo_lead_score.joblib` contienen el mismo
modelo, verificado mediante SHA256 el 16/12/2026.

SHA256:
`72badd4636161c069a8893dfd9557b98e65ffc40f5e79653781722dad0da7f5c`

Random Forest se conserva exclusivamente como modelo
comparativo en los notebooks experimentales.

## 2. URLs

| Entorno | URL |
|---|---|
| DEV | https://hornet-lead-score-dev.onrender.com |
| PRE | Pendiente de despliegue |
| PRO | Pendiente de despliegue |

### Documentación interactiva

La documentación Swagger permite consultar los endpoints, introducir parámetros y ejecutar peticiones desde el navegador.

- Swagger: `/docs`
- ReDoc: `/redoc`

## 3. Endpoints disponibles

### 3.1. GET /

Devuelve información general de la API.

**Respuesta:**

```json
{
  "message": "Bienvenido a Hornet Lead Score API",
  "docs": "/docs",
  "health": "/health"
}
```

### 3.2. GET /health

Comprueba que el servicio está funcionando correctamente.

**Respuesta:**

```json
{
  "status": "ok",
  "message": "Lead Score API funcionando correctamente"
}
```

**Código HTTP:** `200 OK`.

### 3.3. GET /model/info

Devuelve información técnica del modelo cargado.

Incluye:
- Tipo de estimador.
- Pasos del Pipeline.
- Número de variables de entrada.
- Nombres de las variables utilizadas.

**Ejemplo de respuesta:**

```json
{
  "model_type": "HistGradientBoostingRegressor",
  "pipeline_steps": ["pre", "m"],
  "number_of_features": 26,
  "features": [
    "ccaa",
    "sector",
    "sector_nis2"
  ]
}
```

La respuesta real incluye los 26 nombres de las variables.

### 3.4. POST /predict

Realiza una predicción de Lead Score a partir de los datos de una empresa.

**Método:** `POST`

**Content-Type:** `application/json`

**Parámetros de entrada:**

| Variable | Tipo | Descripción |
|---|---|---|
| `ccaa` | string | Comunidad autónoma. |
| `sector` | string | Sector de actividad. |
| `sector_nis2` | string | Indica si el sector está incluido en NIS2. |
| `proveedor_correo` | string | Proveedor de correo electrónico. |
| `proveedor_seguridad_detectado` | string | Proveedor de seguridad detectado. |
| `mx_microsoft_detectado` | string | Detección de MX de Microsoft. |
| `spf_microsoft_detectado` | string | Detección de SPF de Microsoft. |
| `autodiscover_microsoft` | string | Detección de Autodiscover de Microsoft. |
| `spf_policy` | string | Política SPF identificada. |
| `dmarc_policy` | string | Política DMARC identificada. |
| `num_empleados` | number/null | Número de empleados. |
| `facturacion_eur` | number/null | Facturación en euros. |
| `facturacion_por_empleado` | number/null | Facturación por empleado. |
| `num_registros_mx` | number/null | Número de registros MX. |
| `tasa_adopcion_cloud_sector` | number/null | Tasa de adopción cloud del sector. |
| `tasa_incidentes_sector` | number/null | Tasa de incidentes del sector. |
| `tasa_backup_sector` | number/null | Tasa de backup del sector. |
| `tasa_formacion_ciber_sector` | number/null | Tasa de formación en ciberseguridad del sector. |
| `tasa_aumento_inversion_ciber_sector` | number/null | Tasa de aumento de inversión en ciberseguridad. |
| `tasa_incidentes_region` | number/null | Tasa de incidentes de la región. |
| `num_registros_mx_faltante` | number | Indicador de valor ausente. |
| `tasa_adopcion_cloud_sector_faltante` | number | Indicador de valor ausente. |
| `tasa_incidentes_sector_faltante` | number | Indicador de valor ausente. |
| `tasa_backup_sector_faltante` | number | Indicador de valor ausente. |
| `tasa_formacion_ciber_sector_faltante` | number | Indicador de valor ausente. |
| `tasa_aumento_inversion_ciber_sector_faltante` | number | Indicador de valor ausente. |

**Ejemplo de petición:**

```json
{
  "ccaa": "Madrid, Comunidad de",
  "sector": "Industria",
  "sector_nis2": "True",
  "proveedor_correo": "M365",
  "proveedor_seguridad_detectado": "Hornetsecurity",
  "mx_microsoft_detectado": "True",
  "spf_microsoft_detectado": "True",
  "autodiscover_microsoft": "True",
  "spf_policy": "-all",
  "dmarc_policy": "quarantine",
  "num_empleados": 150,
  "facturacion_eur": 5000000,
  "facturacion_por_empleado": 33333.33,
  "num_registros_mx": 2,
  "tasa_adopcion_cloud_sector": 0.65,
  "tasa_incidentes_sector": 0.25,
  "tasa_backup_sector": 0.8,
  "tasa_formacion_ciber_sector": 0.6,
  "tasa_aumento_inversion_ciber_sector": 0.4,
  "tasa_incidentes_region": 0.2,
  "num_registros_mx_faltante": 0,
  "tasa_adopcion_cloud_sector_faltante": 0,
  "tasa_incidentes_sector_faltante": 0,
  "tasa_backup_sector_faltante": 0,
  "tasa_formacion_ciber_sector_faltante": 0,
  "tasa_aumento_inversion_ciber_sector_faltante": 0
}
```

**Ejemplo de respuesta:**

```json
{
  "lead_score": 13.423050616921746,
  "model": "HistGradientBoostingRegressor"
}
```

El campo `lead_score` contiene el valor numérico devuelto por el modelo de regresión. No debe interpretarse directamente como un porcentaje o una probabilidad.

## 4. Validación de datos

La API utiliza un esquema Pydantic (`ml_api/schemas.py`) para validar las entradas.

- Los valores categóricos deben pertenecer a las categorías permitidas.
- Los valores numéricos admiten decimales.
- Las variables numéricas principales pueden recibir `null`.
- Los seis indicadores de valores ausentes deben proporcionarse.
- No se permiten campos adicionales.

Si los datos no cumplen el esquema, FastAPI devuelve un error `422 Unprocessable Entity`.

## 5. Estructura del proyecto

```text
ml_api/
├── __init__.py
├── main.py
├── schemas.py
├── inspect_preprocessing.py
├── models/
│   └── modelo_lead_score.pkl
└── services/
    ├── __init__.py
    └── model_loader.py
```

| Archivo | Función |
|---|---|
| `main.py` | Define la aplicación y sus endpoints. |
| `schemas.py` | Define y valida los datos de entrada. |
| `model_loader.py` | Localiza y carga el modelo. |
| `modelo_lead_score.pkl` | Modelo entrenado y serializado. |
| `inspect_preprocessing.py` | Permite inspeccionar el preprocesamiento del modelo. |

## 6. Ejecución local

Desde la raíz del repositorio:

```powershell
C:\venvs\hornet-data\Scripts\python.exe -m uvicorn ml_api.main:app --reload --port 8001
```

La API estará disponible en:

- API: http://localhost:8001
- Swagger: http://localhost:8001/docs
- ReDoc: http://localhost:8001/redoc

**macOS / Linux:**

```bash
source .venv/bin/activate
python -m uvicorn ml_api.main:app --reload --port 8001
```

## 7. Despliegue

La API dispone de tres entornos previstos, gestionados mediante Render Blueprint:

| Entorno | Rama Git | Servicio |
|---|---|---|
| DEV | `develop` | `hornet-lead-score-dev` |
| PRE | `preproduction` | `hornet-lead-score-pre` |
| PRO | `main` | `hornet-lead-score-pro` |

El comando de arranque utilizado en Render es:

```bash
uvicorn ml_api.main:app --host 0.0.0.0 --port $PORT
```

La versión de Python está fijada mediante `.python-version` para mantener la compatibilidad entre entornos.

---

**Proyecto:** Hornet Data  
**Servicio:** Hornet Lead Score API  
**Tecnología:** Python · FastAPI · Scikit-learn · Render