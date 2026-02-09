"""
Cuotas obrero-patronales IMSS 2026.

Fuente: Ley del Seguro Social y reforma publicada en DOF 16/12/2020.
Incluye incremento gradual de cuota patronal CyV (4o ajuste, vigente desde 01/01/2026).
"""

# UMA diaria 2026 (usada como referencia para topes)
UMA_DIARIA_2026 = 113.14
UMA_MENSUAL_2026 = UMA_DIARIA_2026 * 30.4
UMA_ANUAL_2026 = UMA_DIARIA_2026 * 365

# Salario minimo general 2026
SALARIO_MINIMO_DIARIO_2026 = 278.80
SALARIO_MINIMO_MENSUAL_2026 = SALARIO_MINIMO_DIARIO_2026 * 30.4

# Tope SBC (Salario Base de Cotizacion): 25 UMA diarias
TOPE_SBC_DIARIO = UMA_DIARIA_2026 * 25

# Cuotas por ramo de seguro (porcentaje sobre SBC)
# Formato: (patron_porcentaje, obrero_porcentaje)

# Riesgo de Trabajo (RT) - Clase II por defecto
# Las 5 clases van de I (menor riesgo) a V (mayor riesgo)
RIESGO_TRABAJO = {
    "clase_I": 0.54355,
    "clase_II": 1.13065,
    "clase_III": 2.59840,
    "clase_IV": 4.65325,
    "clase_V": 7.58875,
}

# Enfermedades y Maternidad (EyM)
EYM_CUOTA_FIJA_PATRON = 20.40  # % sobre 1 SM (Art. 106 I LSS)
EYM_EXCEDENTE_PATRON = 1.10    # % sobre excedente de 3 UMA
EYM_EXCEDENTE_OBRERO = 0.40    # % sobre excedente de 3 UMA
EYM_PRESTACIONES_ESPECIE_PATRON = 0.70  # % del SBC
EYM_PRESTACIONES_ESPECIE_OBRERO = 0.25  # % del SBC
EYM_PRESTACIONES_DINERO_PATRON = 0.70   # % del SBC
EYM_PRESTACIONES_DINERO_OBRERO = 0.25   # % del SBC

# Invalidez y Vida (IyV)
IYV_PATRON = 1.75  # % del SBC
IYV_OBRERO = 0.625  # % del SBC

# Guarderias y Prestaciones Sociales
GUARDERIAS_PATRON = 1.00  # % del SBC (solo patron)

# Retiro
RETIRO_PATRON = 2.00  # % del SBC (solo patron)

# Cesantia en Edad Avanzada y Vejez (CyV) - Con incremento gradual 2026
# 4o ajuste desde reforma 2020, vigente 01/01/2026
# La cuota patronal varia segun el SBC del trabajador
CYV_OBRERO = 1.125  # Fija, sin cambios

# Cuota patronal CyV 2026 escalonada por nivel salarial (veces UMA)
CYV_PATRON_ESCALONADO_2026 = [
    (0.00, 1.00, 3.150),    # Hasta 1 UMA: 3.150%
    (1.01, 1.50, 4.202),    # 1.01 a 1.50 UMA: 4.202%
    (1.51, 2.00, 5.254),    # 1.51 a 2.00 UMA: 5.254%
    (2.01, 2.50, 6.306),    # 2.01 a 2.50 UMA: 6.306%
    (2.51, 3.00, 7.358),    # 2.51 a 3.00 UMA: 7.358%
    (3.01, 3.50, 8.410),    # 3.01 a 3.50 UMA: 8.410%
    (3.51, 4.00, 9.462),    # 3.51 a 4.00 UMA: 9.462%
    (4.01, float("inf"), 11.875),  # Mas de 4 UMA: 11.875%
]

# INFONAVIT
INFONAVIT_PATRON = 5.00  # % del SBC (solo patron)

# Factor de integracion minimo (sin prestaciones superiores a ley)
FACTOR_INTEGRACION_MINIMO = 1.0493  # Incluye aguinaldo 15 dias + vacaciones

# Dias de cotizacion por mes
DIAS_MES_IMSS = 30
