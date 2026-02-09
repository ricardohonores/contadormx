"""
Tasas de IVA vigentes en Mexico 2026.

Fuente: Ley del Impuesto al Valor Agregado (LIVA)
"""

# Tasa general IVA
IVA_TASA_GENERAL = 16.0

# Tasa frontera (region fronteriza norte y sur)
IVA_TASA_FRONTERA = 8.0

# Tasa cero (Art. 2-A LIVA)
IVA_TASA_CERO = 0.0

# Actos gravados a tasa 0% (principales)
ACTOS_TASA_CERO = [
    "Alimentos no industrializados",
    "Medicinas de patente",
    "Libros, periodicos y revistas",
    "Semillas y fertilizantes",
    "Maquinaria agricola",
    "Exportacion de bienes y servicios",
    "Calzones y discos menstruales (nuevo 2026)",
]

# Actos exentos de IVA (Art. 9, 15, 20, 25 LIVA)
ACTOS_EXENTOS = [
    "Venta de casa habitacion",
    "Suelo",
    "Servicios de ensenanza (con RVOE)",
    "Transporte publico terrestre de personas",
    "Servicios medicos",
    "Intereses que reciban personas fisicas por creditos hipotecarios para casa habitacion",
    "Servicios profesionales de medicina",
]

# Retencion IVA plataformas digitales 2026
IVA_RETENCION_PLATAFORMAS_DIGITALES = 8.0
IVA_RETENCION_PLATAFORMAS_DIGITALES_ESPECIAL = 100.0  # En supuestos especiales
