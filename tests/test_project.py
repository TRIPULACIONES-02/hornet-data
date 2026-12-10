from fastapi.testclient import TestClient

from src.main import app


# Creamos un cliente para probar la API sin arrancar Uvicorn
client = TestClient(app)


def test_health_check():
    """Comprueba que el endpoint /health funciona correctamente."""

    response = client.get("/health")

    # Comprobamos que la respuesta HTTP es correcta
    assert response.status_code == 200

    # Comprobamos el contenido del JSON
    assert response.json() == {
        "status": "ok",
        "message": "Hornet Data API funcionando correctamente"
    }


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == "Bienvenido a Hornet Data API"


def test_api_info():
    response = client.get("/info")

    assert response.status_code == 200
    assert response.json()["nombre"] == "Hornet Data API"
    assert response.json()["framework"] == "FastAPI"