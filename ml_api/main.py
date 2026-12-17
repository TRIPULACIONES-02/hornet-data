import pandas as pd
from fastapi import FastAPI
from ml_api.services.model_loader import load_model
from ml_api.schemas import LeadScoreInput
from ml_api.security import verify_api_key
from fastapi import Depends

# Cargamos el modelo al iniciar la API
model = load_model()

# Creamos la aplicación
app = FastAPI(
    title="Hornet Lead Score API",
    description="API para realizar predicciones de Lead Scoring",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "Bienvenido a Hornet Lead Score API",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "message": "Lead Score API funcionando correctamente"
    }


@app.get("/model/info")
def model_info(api_key: str = Depends(verify_api_key)):
    return {
        "model_type": type(model.named_steps["m"]).__name__,
        "pipeline_steps": list(model.named_steps.keys()),
        "number_of_features": int(model.n_features_in_),
        "features": model.feature_names_in_.tolist()
    }


@app.post("/predict")
@app.post("/predict")
def predict_lead_score(datos: LeadScoreInput,api_key: str = Depends(verify_api_key)):

    # Convertimos los datos recibidos en un diccionario
    datos_empresa = datos.model_dump()

    # Creamos un DataFrame respetando el orden de las columnas
    df = pd.DataFrame(
        [datos_empresa],
        columns=model.feature_names_in_
    )

    # Ejecutamos la predicción
    prediccion = model.predict(df)[0]

    # Devolvemos el resultado
    return {
        "lead_score": float(prediccion),
        "model": type(model.named_steps["m"]).__name__
    }