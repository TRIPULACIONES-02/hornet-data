from pathlib import Path

from dotenv import dotenv_values
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url


# ==================================================
# 1. CONFIGURACIÓN
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

ENV_PATH = BASE_DIR / ".env.render"

config = dotenv_values(ENV_PATH)

database_url = config.get("DATABASE_URL")

if not database_url:
    raise ValueError(
        "No se encuentra DATABASE_URL en .env.render"
    )


# ==================================================
# 2. CONFIGURACIÓN DE POSTGRESQL Y SSL
# ==================================================

url = make_url(database_url).set(
    drivername="postgresql+psycopg"
)

url = url.update_query_dict({
    "sslmode": "require"
})

engine = create_engine(
    url,
    pool_pre_ping=True,
    connect_args={"connect_timeout": 15}
)


# ==================================================
# 3. COMPROBAR LA CONEXIÓN
# ==================================================

if __name__ == "__main__":

    with engine.connect() as conn:

        resultado = conn.execute(text("""
            SELECT current_database(), current_user
        """)).fetchone()

        ssl_activo = conn.execute(text("""
            SELECT ssl
            FROM pg_stat_ssl
            WHERE pid = pg_backend_pid()
        """)).scalar_one()

        print("=" * 50)
        print("CONEXIÓN CON RENDER CORRECTA")
        print("=" * 50)

        print("Servidor:", url.host)
        print("Base de datos:", resultado[0])
        print("Usuario:", resultado[1])
        print("SSL activo:", ssl_activo)

    engine.dispose()