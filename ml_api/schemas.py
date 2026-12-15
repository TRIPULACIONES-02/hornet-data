from typing import Literal
from pydantic import BaseModel, ConfigDict


class LeadScoreInput(BaseModel):
    """Datos de entrada para calcular el Lead Score."""

    model_config = ConfigDict(extra="forbid")

    # Variables categóricas
    ccaa: Literal[
        "Andalucía", "Aragón", "Asturias, Principado de",
        "Balears, Illes", "Canarias", "Cantabria",
        "Castilla y León", "Castilla-La Mancha", "Cataluña",
        "Comunitat Valenciana", "Extremadura", "Galicia",
        "Madrid, Comunidad de", "Murcia, Región de",
        "Navarra,Comunidad Foral de", "País Vasco", "Rioja, La"
    ]

    sector: Literal[
        "Comercio", "Construcción",
        "Educación, Sanidad y Servicios sociales",
        "Hostelería", "Industria", "Resto de servicios",
        "Transporte y Almacenamiento"
    ]

    sector_nis2: Literal["True", "False"]
    proveedor_correo: Literal["Google", "M365", "Otro"]
    proveedor_seguridad_detectado: Literal[
        "Desconocido", "Hornetsecurity", "Ninguno", "Proofpoint"
    ]
    mx_microsoft_detectado: Literal["True", "False"]
    spf_microsoft_detectado: Literal["True", "False"]
    autodiscover_microsoft: Literal["True", "False"]
    spf_policy: Literal["-all", "?all", "ausente", "otro", "~all"]
    dmarc_policy: Literal["ausente", "none", "quarantine", "reject"]

    # Variables numéricas
    num_empleados: float | None
    facturacion_eur: float | None
    facturacion_por_empleado: float | None
    num_registros_mx: float | None
    tasa_adopcion_cloud_sector: float | None
    tasa_incidentes_sector: float | None
    tasa_backup_sector: float | None
    tasa_formacion_ciber_sector: float | None
    tasa_aumento_inversion_ciber_sector: float | None
    tasa_incidentes_region: float | None

    # Indicadores de valores ausentes
    num_registros_mx_faltante: float
    tasa_adopcion_cloud_sector_faltante: float
    tasa_incidentes_sector_faltante: float
    tasa_backup_sector_faltante: float
    tasa_formacion_ciber_sector_faltante: float
    tasa_aumento_inversion_ciber_sector_faltante: float