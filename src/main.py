from fastapi import FastAPI

# Creamos la aplicación FastAPI
app = FastAPI(
    title="Hornet Data API",
    description="API del proyecto Hornet Data",
    version="1.0.0"
)


# Endpoint de bienvenida
@app.get("/")
def home():
    return {
        "message": "Bienvenido a Hornet Data API",
        "docs": "/docs",
        "health": "/health"
    }


# Endpoint para comprobar que la API funciona
@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "message": "Hornet Data API funcionando correctamente"
    }


# Endpoint con información general de la API
@app.get("/info")
def api_info():
    return {
        "nombre": "Hornet Data API",
        "version": "1.0.0",
        "framework": "FastAPI",
        "estado": "En desarrollo"
    }