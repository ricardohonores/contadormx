"""
Tasas del Impuesto Especial sobre Produccion y Servicios (IEPS) 2026.

Fuente: Reforma publicada en DOF 07/11/2025.
"""

# Bebidas saborizadas (por litro)
IEPS_BEBIDAS_AZUCAR_POR_LITRO = 3.0818     # Con azucares anadidos
IEPS_BEBIDAS_EDULCORANTE_POR_LITRO = 1.50   # Con edulcorantes

# Bebidas alcoholicas (porcentaje sobre precio)
IEPS_ALCOHOL = {
    "hasta_14_grados": 26.50,
    "de_14_a_20_grados": 30.00,
    "mas_de_20_grados": 53.00,
}

# Tabaco
IEPS_CIGARROS_POR_CIGARRO = 0.6117  # Cuota por cigarro
IEPS_CIGARROS_TASA = 160.00  # % ad valorem
IEPS_PUROS_TASA = 160.00
IEPS_TABACO_OTROS_TASA = 30.40

# Combustibles (cuota por litro, actualizable)
IEPS_GASOLINA_REGULAR = 5.91
IEPS_GASOLINA_PREMIUM = 5.01
IEPS_DIESEL = 6.54

# Videojuegos violentos (NUEVO 2026)
IEPS_VIDEOJUEGOS_VIOLENTOS_TASA = 8.00  # %
IEPS_VIDEOJUEGOS_SUSCRIPCION_PRESUNCION = 70.0  # % presunto si no hay desglose

# Apuestas y sorteos
IEPS_APUESTAS_TASA = 30.00  # %

# Alimentos no basicos (alto contenido calorico)
IEPS_ALIMENTOS_CALORICOS_TASA = 8.00  # %

# Plaguicidas (segun categoria toxicologica)
IEPS_PLAGUICIDAS = {
    "categoria_1_2": 9.00,
    "categoria_3": 7.00,
    "categoria_4": 6.00,
}
