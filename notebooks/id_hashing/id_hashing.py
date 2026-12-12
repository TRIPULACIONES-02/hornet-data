from pathlib import Path
import pandas as pd
import hashlib

# 1. Ruta del CSV (carpeta hermana: manejo_nulls)
RUTA_CSV = Path("../manejo_nulls/empresas_sinteticas_limpias_con_y.csv")

# 2. Leer el CSV
df = pd.read_csv(RUTA_CSV)

# 3. Columnas que se utilizarán para generar el hash
columnas_hash = [
    "empresa_id",
    "nombre",
    "dominio",
    "sector",
    "lat",
    "lon",
    "provincia"
]

# 4. Comprobar que existen todas las columnas
faltantes = [col for col in columnas_hash if col not in df.columns]

if faltantes:
    raise ValueError(f"Faltan estas columnas en el CSV: {faltantes}")

# 5. Función para generar el hash SHA-256
def generar_hash(fila):
    valores = fila[columnas_hash].fillna("").astype(str)
    contenido = "|".join(valores)
    return hashlib.sha256(contenido.encode("utf-8")).hexdigest()

# 6. Crear la columna hash_pk
df["hash_pk"] = df.apply(generar_hash, axis=1)

# 7. Mover hash_pk a la primera posición
df.insert(0, "hash_pk", df.pop("hash_pk"))

# 8. Guardar el CSV resultante
ruta_salida = Path("empresas_con_hash.csv")
df.to_csv(ruta_salida, index=False, encoding="utf-8")

# 9. Mostrar resultados
print("Hash generado correctamente.")
print(f"Archivo guardado en: {ruta_salida.resolve()}")
print(df[["hash_pk"] + columnas_hash].head())