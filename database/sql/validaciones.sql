SELECT
    current_database() AS base_de_datos,
    COUNT(*) AS total_empresas,
    COUNT(DISTINCT empresa_id) AS ids_unicos,
    COUNT(y_lead_score) AS scores_disponibles,
    COUNT(*) - COUNT(y_lead_score) AS scores_nulos,
    COUNT(*) FILTER (
        WHERE num_registros_mx_faltante IS TRUE
    ) AS mx_imputados
FROM public.empresas;

SELECT
    dataset_split,
    COUNT(*) AS empresas,
    COUNT(y_lead_score) AS scores_disponibles
FROM public.empresas
GROUP BY dataset_split
ORDER BY dataset_split;