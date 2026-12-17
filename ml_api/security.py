import os
import secrets
from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader


API_KEY_NAME = "X-API-Key"

api_key_header = APIKeyHeader(
    name=API_KEY_NAME,
    auto_error=False
)


def verify_api_key(api_key: str = Security(api_key_header)):
    """
    Comprueba que la API Key recibida coincide
    con la configurada en las variables de entorno.
    """

    expected_api_key = os.getenv("LEAD_SCORE_API_KEY")

    if not expected_api_key:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="API Key no configurada en el servidor"
        )

    if not api_key or not secrets.compare_digest(
        api_key, expected_api_key
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API Key inválida o no proporcionada"
        )

    return api_key