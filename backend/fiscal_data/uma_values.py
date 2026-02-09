"""
Valores de la Unidad de Medida y Actualizacion (UMA) 2026.

Fuente: INEGI, publicado en DOF.
"""

UMA_DIARIA_2026 = 113.14
UMA_MENSUAL_2026 = UMA_DIARIA_2026 * 30.4  # 3,439.46
UMA_ANUAL_2026 = UMA_DIARIA_2026 * 365     # 41,296.10

# Limite de deducciones personales: 5 veces la UMA anual
LIMITE_DEDUCCIONES_UMA = UMA_ANUAL_2026 * 5  # ~206,480.50
