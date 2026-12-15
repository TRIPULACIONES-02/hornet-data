# Base de datos PostgreSQL — Hornetsecurity

## Objetivo

Centralizar los datos sintéticos del proyecto Hornetsecurity en una base de datos PostgreSQL, disponible tanto en local como en la nube mediante Render.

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

La tabla `public.empresas` contiene 5.000 empresas sintéticas y 56 columnas.

| Indicador | Total |
|---|---:|
| Empresas | 5.000 |
| Columnas | 56 |
| Empresas de entrenamiento | 4.300 |
| Empresas de prueba | 700 |
| Lead scores disponibles | 4.900 |
| Lead scores desconocidos | 100 |

La columna `dataset_split` permite identificar las empresas de entrenamiento y prueba sin modificar la partición original del modelo de Machine Learning.

Los datos de prueba quedan reservados para la evaluación final del modelo.

## Entornos disponibles

| Parámetro | Local | Render |
|---|---|---|
| Motor | PostgreSQL | PostgreSQL |
| Base de datos | hornetsecurity_db | db_hornetdata |
| Puerto | 5432 | 5432 |
| Tabla | public.empresas | public.empresas |
| Ubicación | Equipo local | Frankfurt |
| Conexión SSL | Según configuración local | Requerida |

## Instalación de dependencias

Desde la raíz del repositorio:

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

Colocar los CSV de entrenamiento y prueba de la versión correspondiente en `database/data/`.

Ejecutar el notebook:

`database/notebooks/creacion_dataset_bbdd.ipynb`

Este notebook consolida ambos datasets y genera `empresas_postgresql.csv`, conservando los archivos originales.

## Conexión local

```bash
python database/scripts/conexion_bbdd.py
```

## Conexión con Render

```bash
python database/scripts/conexion_render.py
```

## Carga de datos

Para una base de datos local sin la tabla previamente creada:

```bash
python database/scripts/cargar_datos.py
```

Para una base de datos remota sin la tabla previamente creada:

```bash
python database/scripts/cargar_datos_render.py
```

La base de datos desplegada en Render ya contiene los datos, por lo que no es necesario volver a ejecutar la carga para consultarlos.

## Validación de datos

Las consultas de comprobación se encuentran en:

`database/sql/validaciones.sql`

Pueden ejecutarse desde el Query Tool de pgAdmin.

## Seguridad y limitaciones

- Las credenciales están excluidas del control de versiones.
- La conexión remota utiliza SSL.
- Los datasets generados no se incluyen en GitHub.
- El plan gratuito de Render tiene una duración de 30 días.
- Queda pendiente revisar las restricciones de acceso externo y verificar la igualdad íntegra entre los datos locales y remotos.
- La compatibilidad de las dependencias se ha comprobado en el entorno local de macOS.

## Alcance

Esta implementación permite almacenar y consultar los datos del proyecto sin modificar los modelos de Machine Learning, los datasets originales ni la API existente.