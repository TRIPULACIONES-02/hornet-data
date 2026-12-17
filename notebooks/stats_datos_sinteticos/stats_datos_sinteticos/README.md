# stats_datos_sinteticos (NO va a GitHub)

Carpeta de trabajo para sacar las estadísticas reales con las que se generan los datos sintéticos.

## Qué hay
```
stats_datos_sinteticos/
├── datos_brutos/                       ← datasets originales (no se suben)
│   ├── dirce_empresas_ccaa_sector.csv    INE DIRCE: empresas por comunidad y sector
│   ├── MUNICIPIOS_cnig.csv               CNIG: municipios con población, lat y lon
│   ├── ine_estructural_empresas.csv      INE Estadística Estructural de Empresas (cifra de negocios y personal, tramo 250+)
│   ├── ine_tic_seguridad_2025.xlsx       INE Encuesta TIC 2025: backup, formación, incidentes
│   └── medicion_mx_189_empresas.csv      Medición propia de MX (proveedor de correo y competidor)
├── sacar_estadisticas.ipynb            ← lee datos_brutos/ y calcula todo
└── salida/
    └── parametros_generador.json       ← ÚNICO archivo que se copia al repo del proyecto
```

## Cómo se usa
1. Abrir `sacar_estadisticas.ipynb` y ejecutar todas las celdas (necesita pandas y openpyxl).
2. Se genera `salida/parametros_generador.json`.
3. Copiar ese JSON al repo del proyecto. El generador del repo solo lee el JSON; no necesita ningún CSV.

Si se cambia algún dataset (por ejemplo, un DIRCE filtrado por 250+ empleados), se vuelve a ejecutar el notebook y se copia el JSON nuevo.

## Supuestos y limitaciones (para el README del proyecto)
- **DIRCE**: cuenta empresas de todos los tamaños, no solo de 250+. Por eso Industria pesa poco (5 %).
- **Municipios**: solo los de 10.000 habitantes o más, ponderados por población.
- **Facturación**: Industria y Comercio con su dato exacto de 250+. Las secciones de Servicios se ajustan con el factor de tamaño del total de Servicios. **Construcción no tiene dato**: se usa el valor del total de Servicios.
- **MX**: 189 organizaciones (incluye algunas fundaciones y organismos públicos). Proofpoint = matriz de Hornetsecurity, no competidor.
- **Encuesta TIC**: empresas de 10+ empleados; las de 250+ probablemente tengan valores algo más altos.
- **NIS2**: los sectores del DIRCE son grupos amplios; que lo revise Ciber.
