# Base de datos PostgreSQL — Hornetsecurity

**Última actualización: 16/12/2026**

## Objetivo

Centralizar los datos sintéticos del proyecto Hornetsecurity en una base de datos PostgreSQL, disponible tanto en local como en la nube mediante Render.

La implementación permite almacenar y consultar la información de las empresas utilizando `hash_pk` como clave primaria, manteniendo la trazabilidad de los datos originales y la partición utilizada durante el desarrollo de Machine Learning.

## Tecnologías utilizadas

- PostgreSQL
- Render
- pgAdmin 4
- Python
- Pandas
- SQLAlchemy
- Psycopg
- Python-dotenv
- Jupyter Notebook
- uv

## Estructura de la base de datos

La tabla `public.empresas` contiene 5.000 empresas sintéticas y 57 columnas.

| Indicador | Total |
|---|---:|
| Empresas | 5.000 |
| Columnas | 57 |
| Hashes únicos | 5.000 |
| Identificadores únicos | 5.000 |
| Hashes inválidos | 0 |
| Empresas de entrenamiento | 4.300 |
| Empresas de prueba | 700 |
| Lead scores disponibles | 4.900 |
| Lead scores desconocidos | 100 |
| Señales MX Microsoft desconocidas | 100 |
| Recuentos MX imputados | 100 |

### Claves e identificadores

| Campo | Tipo PostgreSQL | Función |
|---|---|---|
| `hash_pk` | TEXT | Clave primaria |
| `empresa_id` | TEXT | Identificador único original |
| `dataset_split` | TEXT | Partición de entrenamiento o prueba |
| `cnae_code` | TEXT | Código CNAE, conservando los ceros iniciales |

La clave primaria `hash_pk` contiene identificadores hexadecimales de 64 caracteres, únicos y no nulos.

Se mantienen índices sobre las columnas `dominio`, `sector` y `ccaa` para facilitar las consultas.

### Distribución de los datos

| Partición | Empresas | Lead scores disponibles | Lead scores nulos |
|---|---:|---:|---:|
| Train | 4.300 | 4.200 | 100 |
| Test | 700 | 700 | 0 |
| Total | 5.000 | 4.900 | 100 |

La columna `dataset_split` permite identificar las empresas de entrenamiento y prueba sin modificar la partición original del modelo de Machine Learning.

Los datos de prueba quedan reservados para la evaluación final del modelo. Su almacenamiento en PostgreSQL no implica su utilización para entrenar modelos.

### Etiquetas disponibles

| Etiqueta | Valores disponibles | Valores nulos |
|---|---:|---:|
| `y_compatibilidad` | 4.965 | 35 |
| `y_email_security` | 4.900 | 100 |
| `y_backup` | 5.000 | 0 |
| `y_awareness` | 5.000 | 0 |
| `y_dmarc` | 4.900 | 100 |
| `y_lead_score` | 4.900 | 100 |

Las etiquetas se conservan sin recalcular y representan puntuaciones de escenario generadas a partir de datos sintéticos.

Los valores desconocidos se almacenan como NULL cuando corresponde. No se interpretan como ausencia confirmada de una tecnología o servicio.

## Entornos disponibles

| Parámetro | Local | Render |
|---|---|---|
| Motor | PostgreSQL | PostgreSQL |
| Base de datos | hornetsecurity_db | db_hornetdata |
| Puerto | 5432 | 5432 |
| Tabla | public.empresas | public.empresas |
| Clave primaria | hash_pk | hash_pk |
| Ubicación | Equipo local | Frankfurt |
| Conexión SSL | Según configuración local | Requerida |

## Estructura de archivos

| Archivo | Función |
|---|---|
| `data/empresas_con_hash.csv` | Fuente principal de los datos |
| `data/empresas_sinteticas_train.csv` | Partición original de entrenamiento |
| `data/empresas_sinteticas_test.csv` | Partición original de prueba |
| `data/empresas_postgresql_hash.csv` | Dataset definitivo para PostgreSQL |
| `notebooks/creacion_dataset_bbdd.ipynb` | Preparación y validación del dataset |
| `scripts/conexion_bbdd.py` | Conexión local |
| `scripts/conexion_render.py` | Conexión remota |
| `scripts/cargar_datos.py` | Carga de datos local |
| `scripts/cargar_datos_render.py` | Carga de datos remota |
| `sql/validaciones.sql` | Consultas de comprobación |
| `.env` | Credenciales locales |
| `.env.render` | Credenciales remotas |

El archivo histórico `empresas_postgresql.csv` ya no es necesario para ejecutar los scripts de carga.

## Instalación de dependencias

Desde la raíz del repositorio y con el entorno virtual activado:

```bash
uv pip install -r requirements.txt
```

## Configuración de credenciales

Crear el archivo `database/.env` para la conexión local:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=hornetsecurity_db
DB_USER=hornet_user
DB_PASSWORD=TU_CONTRASEÑA
```

Crear el archivo `database/.env.render` para la conexión remota:

```env
DATABASE_URL="TU_EXTERNAL_DATABASE_URL"
```

Las credenciales deben obtenerse por un canal seguro y nunca deben publicarse en GitHub.

## Preparación de los datos

Colocar los siguientes CSV de la versión correspondiente en `database/data/`:

- `empresas_con_hash.csv`
- `empresas_sinteticas_train.csv`
- `empresas_sinteticas_test.csv`

Ejecutar todas las celdas del notebook:

`database/notebooks/creacion_dataset_bbdd.ipynb`

El proceso realiza las siguientes operaciones:

1. Carga del dataset con hash como fuente principal.
2. Validación de dimensiones e identificadores.
3. Comprobación de unicidad y formato de los hashes.
4. Recuperación de la partición original mediante `empresa_id`.
5. Comparación de las variables con los CSV originales.
6. Validación de las seis etiquetas y sus valores nulos.
7. Exportación del dataset definitivo.
8. Verificación de integridad mediante SHA-256.

El archivo generado es:

`database/data/empresas_postgresql_hash.csv`

Contiene 5.000 filas y 57 columnas.

El notebook no sobrescribe los CSV originales. Si el archivo de salida ya existe, verifica que su contenido sea idéntico antes de continuar.

## Conexión local

```bash
python database/scripts/conexion_bbdd.py
```

## Conexión con Render

```bash
python database/scripts/conexion_render.py
```

La conexión remota utiliza SSL.

## Carga de datos

Los dos scripts utilizan exclusivamente `empresas_postgresql_hash.csv` como archivo de entrada.

Para una base de datos local sin la tabla previamente creada:

```bash
python database/scripts/cargar_datos.py
```

Para una base de datos remota sin la tabla previamente creada:

```bash
python database/scripts/cargar_datos_render.py
```

Los scripts realizan la conversión de tipos, crean la tabla, establecen las restricciones de integridad y ejecutan las validaciones correspondientes dentro de una transacción.

Si la tabla `public.empresas` ya existe, el proceso se cancela para evitar sobrescribir los datos.

**Las bases de datos actuales, tanto local como remota, ya contienen el dataset corregido. No es necesario volver a ejecutar los scripts de carga para consultarlas.**

## Validación de datos

Las consultas de comprobación se encuentran en:

`database/sql/validaciones.sql`

Pueden ejecutarse desde el Query Tool de pgAdmin.

Las comprobaciones incluyen:

- Identificación de la base de datos.
- Número de empresas y columnas.
- Unicidad y formato de los hashes.
- Unicidad de los identificadores originales.
- Distribución de entrenamiento y prueba.
- Disponibilidad de las seis etiquetas.
- Comprobación de la clave primaria.
- Señales MX desconocidas y recuentos imputados.
- Comparación de la huella digital del dataset.
- Existencia de la tabla de respaldo.

### Integridad entre PostgreSQL local y Render

El 16/12/2026 se verificó la coincidencia del contenido de ambas tablas mediante un checksum calculado sobre todas las filas y columnas, ordenadas por `hash_pk`.

| Entorno | Empresas | Checksum MD5 |
|---|---:|---|
| Local | 5.000 | `e2935d2149bad2709ee1b9f11bd459c3` |
| Render | 5.000 | `e2935d2149bad2709ee1b9f11bd459c3` |

Ambas bases de datos presentaron el mismo resultado.

## Historial de actualización

### 16/12/2026 — Corrección del dataset y clave primaria

- Sustitución del dataset de origen por la versión correcta de `empresas_con_hash.csv`.
- Incorporación de `hash_pk` como clave primaria.
- Conservación de `empresa_id` como identificador único.
- Recuperación de la partición original de entrenamiento y prueba.
- Actualización de PostgreSQL local y Render.
- Verificación de cero diferencias en las variables comunes respecto al dataset original.
- Comprobación de igualdad entre ambas bases de datos.
- Actualización del notebook de preparación.
- Simplificación de los scripts de carga.
- Actualización de las consultas SQL de validación.

### Tabla de respaldo

Durante la migración se conservó la tabla anterior bajo el nombre:

`public.empresas_backup`

La tabla operativa es `public.empresas`.

La tabla de respaldo no debe utilizarse como fuente principal de datos ni eliminarse sin una revisión previa del equipo.

En instalaciones nuevas no es necesario crear esta tabla de respaldo.

## Seguridad y limitaciones

- Las credenciales deben permanecer excluidas del control de versiones.
- La conexión remota utiliza SSL.
- Los datasets generados no se incluyen en GitHub.
- El plan gratuito de Render contratado tiene una duración de 30 días.
- Queda pendiente revisar las restricciones de acceso externo.
- Queda pendiente verificar los scripts definitivos mediante una instalación vacía.
- Queda pendiente ejecutar conjuntamente las consultas SQL actualizadas.
- La compatibilidad de las dependencias se comprobó previamente en el entorno local de macOS.
- Los datos son sintéticos y no representan una validación comercial de empresas reales.

## Alcance

Esta implementación permite almacenar y consultar los datos sintéticos del proyecto sin modificar los modelos de Machine Learning, los datasets originales de entrenamiento y prueba ni la API existente.

La integración de PostgreSQL con la API o con la aplicación de Full Stack no forma parte de esta actualización.