from pathlib import Path
from decimal import Decimal

import pandas as pd

from sqlalchemy import (
    text,
    Text,
    Integer,
    Boolean,
    Float,
    Numeric,
    inspect
)

from conexion_render import engine


# ==================================================
# 1. CONFIGURACIÓN DE RUTAS
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

CSV_PATH = BASE_DIR / "data" / "empresas_postgresql.csv"

if not CSV_PATH.is_file():
    raise FileNotFoundError(
        f"No se encuentra el archivo: {CSV_PATH}"
    )


# ==================================================
# 2. CARGA DEL DATASET
# ==================================================

df = pd.read_csv(
    CSV_PATH,
    dtype=str,
    keep_default_na=False
)

print("=" * 60)
print("CARGA DE DATOS - HORNETSECURITY")
print("=" * 60)

print("Dataset cargado:", df.shape)


# ==================================================
# 3. VALIDACIÓN INICIAL
# ==================================================

assert df.shape == (5000, 56), (
    "Las dimensiones del dataset no son correctas"
)

assert df["empresa_id"].str.strip().ne("").all(), (
    "Existen identificadores vacíos"
)

assert df["empresa_id"].is_unique, (
    "Existen identificadores duplicados"
)

assert df["dataset_split"].value_counts().to_dict() == {
    "train": 4300,
    "test": 700
}, "La partición original no coincide"

print("Validación inicial correcta")


# ==================================================
# 4. CLASIFICACIÓN DE VARIABLES
# ==================================================

columnas_enteras = [
    "num_empleados",
    "num_registros_mx"
]

columnas_economicas = [
    "facturacion_eur",
    "facturacion_por_empleado"
]

columnas_booleanas = [
    "usa_windows",
    "mx_microsoft_detectado",
    "spf_microsoft_detectado",
    "autodiscover_microsoft",
    "usa_cloud",
    "usa_ofimatica_cloud",
    "spf_configurado",
    "dmarc_configurado",
    "sector_nis2",
    "tiene_backup",
    "formacion_ciber",
    "incidente_previo",
    "competidor_externo_detectado",
    "hornetsecurity_detectado"
]

columnas_faltantes = [
    col for col in df.columns
    if col.endswith("_faltante")
]

columnas_booleanas += columnas_faltantes

columnas_decimales = [
    "lat",
    "lon",
    "peso_muestral_ccaa_sector"
]

columnas_decimales += [
    col for col in df.columns
    if (
        col.startswith("tasa_")
        or col.startswith("y_")
    )
    and not col.endswith("_faltante")
]

columnas_requeridas = (
    columnas_enteras
    + columnas_economicas
    + columnas_booleanas
    + columnas_decimales
    + ["empresa_id", "dominio", "sector",
       "ccaa", "cnae_code", "dataset_split"]
)

columnas_ausentes = set(columnas_requeridas) - set(df.columns)

if columnas_ausentes:
    raise ValueError(
        f"Faltan columnas: {columnas_ausentes}"
    )


# ==================================================
# 5. CONFIGURACIÓN DE TIPOS SQL
# ==================================================

# Por defecto, las columnas se almacenan como texto.

tipos_sql = {
    col: Text()
    for col in df.columns
}


# ==================================================
# 6. TRATAMIENTO DE VALORES VACÍOS
# ==================================================

# Los valores vacíos se convierten en nulos.
# No se modifican los archivos CSV originales.

df = df.replace(
    r"^\s*$",
    None,
    regex=True
)


# ==================================================
# 7. CONVERSIÓN DE VARIABLES ENTERAS
# ==================================================

for col in columnas_enteras:

    df[col] = pd.to_numeric(
        df[col],
        errors="raise"
    ).astype("Int64")

    tipos_sql[col] = Integer()

print("Variables enteras convertidas correctamente")


# ==================================================
# 8. CONVERSIÓN DE VARIABLES ECONÓMICAS
# ==================================================

for col in columnas_economicas:

    df[col] = df[col].map(
        lambda valor: (
            None
            if pd.isna(valor)
            else Decimal(str(valor))
        )
    )

    tipos_sql[col] = Numeric()

print("Variables económicas convertidas correctamente")


# ==================================================
# 9. CONVERSIÓN DE VARIABLES DECIMALES
# ==================================================

for col in columnas_decimales:

    df[col] = pd.to_numeric(
        df[col],
        errors="raise"
    )

    tipos_sql[col] = Float(53)

print("Variables decimales convertidas correctamente")


# ==================================================
# 10. CONVERSIÓN SEGURA DE BOOLEANOS
# ==================================================

mapa_booleanos = {
    "true": True,
    "false": False,
    "1": True,
    "0": False,
    "1.0": True,
    "0.0": False
}

valores_desconocidos = {
    "",
    "desconocido",
    "unknown",
    "nan",
    "none",
    "null",
    "<na>",
    "n/a"
}

print("\nConversión de variables booleanas:")

for col in columnas_booleanas:

    # Normalizar mayúsculas y espacios.

    valores = (
        df[col]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    # Convertir estados desconocidos en nulos.

    valores = valores.mask(
        valores.isin(valores_desconocidos),
        pd.NA
    )

    # Detectar valores inesperados.

    invalidos = valores[
        valores.notna()
        & ~valores.isin(mapa_booleanos)
    ]

    if not invalidos.empty:

        print(f"\nERROR EN COLUMNA: {col}")
        print(invalidos.value_counts())

        raise ValueError(
            f"Valores booleanos no reconocidos en {col}"
        )

    # Convertir a booleano nullable.

    df[col] = valores.map(
        mapa_booleanos
    ).astype("boolean")

    tipos_sql[col] = Boolean()

    print(
        f"  {col}: OK | "
        f"Nulos: {df[col].isna().sum()}"
    )


# ==================================================
# 11. VALIDACIÓN DE ETIQUETAS Y TRAZABILIDAD
# ==================================================

columnas_y = [
    col for col in df.columns
    if col.startswith("y_")
]

assert len(columnas_y) == 6

for col in columnas_y:

    valores = df[col].dropna()

    assert valores.between(0, 100).all(), (
        f"Valores fuera de rango en {col}"
    )

assert df["y_lead_score"].isna().sum() == 100

assert df["y_lead_score"].notna().sum() == 4900

assert df["cnae_code"].str.fullmatch(
    r"\d{3}"
).fillna(False).all()

assert df[columnas_faltantes].notna().all().all()

print("\nEtiquetas y trazabilidad verificadas")


# ==================================================
# 12. COMPROBAR SI EXISTE LA TABLA
# ==================================================

inspector = inspect(engine)

if inspector.has_table("empresas", schema="public"):

    raise RuntimeError(
        "La tabla empresas ya existe. "
        "Se cancela la carga para evitar sobrescribir datos."
    )


# ==================================================
# 13. CREACIÓN DE LA TABLA E IMPORTACIÓN
# ==================================================

print("\nConectando con PostgreSQL...")

with engine.begin() as conn:

    df.to_sql(
        name="empresas",
        con=conn,
        schema="public",
        if_exists="fail",
        index=False,
        dtype=tipos_sql,
        chunksize=500
    )

    print("Tabla empresas creada")


    # Crear clave primaria.

    conn.execute(text("""
        ALTER TABLE public.empresas
        ADD PRIMARY KEY (empresa_id)
    """))


    # Proteger la partición original.

    conn.execute(text("""
        ALTER TABLE public.empresas
        ALTER COLUMN dataset_split SET NOT NULL,
        ADD CONSTRAINT check_dataset_split
        CHECK (dataset_split IN ('train', 'test'))
    """))


    # Crear índices.

    conn.execute(text("""
        CREATE INDEX idx_empresas_dominio
        ON public.empresas (dominio)
    """))

    conn.execute(text("""
        CREATE INDEX idx_empresas_sector
        ON public.empresas (sector)
    """))

    conn.execute(text("""
        CREATE INDEX idx_empresas_ccaa
        ON public.empresas (ccaa)
    """))

    print("Clave primaria e índices creados")


    # ==============================================
    # 14. VALIDACIÓN DE LOS DATOS IMPORTADOS
    # ==============================================

    total = conn.execute(text("""
        SELECT COUNT(*)
        FROM public.empresas
    """)).scalar_one()

    assert total == 5000


    total_columnas = conn.execute(text("""
        SELECT COUNT(*)
        FROM information_schema.columns
        WHERE table_schema = 'public'
          AND table_name = 'empresas'
    """)).scalar_one()

    assert total_columnas == 56


    distribucion = conn.execute(text("""
        SELECT dataset_split, COUNT(*)
        FROM public.empresas
        GROUP BY dataset_split
        ORDER BY dataset_split
    """)).fetchall()

    assert dict(distribucion) == {
        "train": 4300,
        "test": 700
    }


    scores_disponibles = conn.execute(text("""
        SELECT COUNT(y_lead_score)
        FROM public.empresas
    """)).scalar_one()

    assert scores_disponibles == 4900


    scores_nulos = conn.execute(text("""
        SELECT COUNT(*)
        FROM public.empresas
        WHERE y_lead_score IS NULL
    """)).scalar_one()

    assert scores_nulos == 100


    mx_desconocidos = conn.execute(text("""
        SELECT COUNT(*)
        FROM public.empresas
        WHERE mx_microsoft_detectado IS NULL
    """)).scalar_one()

    assert mx_desconocidos == 100


    mx_imputados = conn.execute(text("""
        SELECT COUNT(*)
        FROM public.empresas
        WHERE num_registros_mx_faltante IS TRUE
    """)).scalar_one()

    assert mx_imputados == 100


# ==================================================
# 15. RESULTADO FINAL
# ==================================================

print("\n" + "=" * 60)
print("CARGA COMPLETADA CORRECTAMENTE")
print("=" * 60)

print("Servidor:", engine.url.host)
print("Base de datos:", engine.url.database)
print("Tabla: public.empresas")
print("Empresas importadas:", total)
print("Columnas:", total_columnas)
print("Lead scores disponibles:", scores_disponibles)
print("Lead scores nulos:", scores_nulos)
print("Señales MX Microsoft desconocidas:", mx_desconocidos)
print("Recuentos MX imputados:", mx_imputados)

print("\nDistribución del dataset:")

for conjunto, cantidad in distribucion:
    print(f"  {conjunto}: {cantidad}")

print("\nTodas las validaciones superadas")

engine.dispose()