-- ==================================================
-- HORNETSECURITY - VALIDACIONES POSTGRESQL
-- Actualización: 16/12/2026
-- ==================================================


-- 1. Identificación de la base de datos

SELECT
    current_database() AS base_de_datos,
    current_user AS usuario;


-- 2. Validación general del dataset

SELECT
    COUNT(*) AS total_empresas,
    COUNT(DISTINCT hash_pk) AS hashes_unicos,
    COUNT(DISTINCT empresa_id) AS ids_unicos,
    COUNT(*) FILTER (
        WHERE hash_pk IS NULL
        OR hash_pk !~ '^[a-fA-F0-9]{64}$'
    ) AS hashes_invalidos,
    COUNT(y_lead_score) AS scores_disponibles,
    COUNT(*) - COUNT(y_lead_score) AS scores_nulos,
    COUNT(*) FILTER (
        WHERE mx_microsoft_detectado IS NULL
    ) AS mx_microsoft_desconocidos,
    COUNT(*) FILTER (
        WHERE num_registros_mx_faltante IS TRUE
    ) AS mx_imputados
FROM public.empresas;


-- 3. Número de columnas

SELECT COUNT(*) AS total_columnas
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name = 'empresas';


-- 4. Distribución de entrenamiento y prueba

SELECT
    dataset_split,
    COUNT(*) AS empresas,
    COUNT(y_lead_score) AS scores_disponibles,
    COUNT(*) - COUNT(y_lead_score) AS scores_nulos
FROM public.empresas
GROUP BY dataset_split
ORDER BY dataset_split;


-- 5. Comprobación de la clave primaria

SELECT
    conname AS restriccion,
    pg_get_constraintdef(oid) AS definicion
FROM pg_constraint
WHERE conrelid = 'public.empresas'::regclass
  AND contype = 'p';


-- 6. Valores nulos de las etiquetas

SELECT
    COUNT(*) - COUNT(y_compatibilidad)
        AS compatibilidad_nulos,
    COUNT(*) - COUNT(y_email_security)
        AS email_security_nulos,
    COUNT(*) - COUNT(y_backup)
        AS backup_nulos,
    COUNT(*) - COUNT(y_awareness)
        AS awareness_nulos,
    COUNT(*) - COUNT(y_dmarc)
        AS dmarc_nulos,
    COUNT(*) - COUNT(y_lead_score)
        AS lead_score_nulos
FROM public.empresas;


-- 7. Huella digital del dataset
-- Permite comparar PostgreSQL local y Render.

SELECT
    current_database() AS base_de_datos,
    COUNT(*) AS total_empresas,
    MD5(
        STRING_AGG(
            to_jsonb(e)::text,
            E'\n' ORDER BY hash_pk
        )
    ) AS checksum_dataset
FROM public.empresas AS e;


-- 8. Comprobación de la tabla de respaldo
-- Disponible en las bases de datos migradas.

SELECT
    to_regclass('public.empresas_backup')
    IS NOT NULL AS backup_disponible;