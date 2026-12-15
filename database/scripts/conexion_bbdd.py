import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# Cargar las credenciales
BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

# Configurar la conexión
url = URL.create(
    drivername="postgresql+psycopg",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME")
)

# Crear el motor de conexión
engine = create_engine(url, pool_pre_ping=True)

# Comprobar la conexión
if __name__ == "__main__":
    with engine.connect() as conn:
        resultado = conn.execute(
            text("SELECT current_database(), current_user")
        ).fetchone()

        print("Conexión establecida correctamente")
        print("Base de datos:", resultado[0])
        print("Usuario:", resultado[1])