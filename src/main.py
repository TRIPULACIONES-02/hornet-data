from fastapi import FastAPI

# Creamos la aplicación FastAPI
app = FastAPI(
    title="Hornet Data API",
    description="API del proyecto Hornet Data",
    version="1.0.0"
)


# Endpoint para comprobar que la API funciona
@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "message": "Hornet Data API funcionando correctamente"
    }