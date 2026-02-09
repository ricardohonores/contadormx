"""
Dependencias centralizadas para inyeccion (DI) en FastAPI.

Re-exporta las dependencias comunes usadas en los routers.
"""

from auth.dependencies import get_current_admin, get_current_user, get_optional_user
from database.config import get_db

__all__ = [
    "get_db",
    "get_current_user",
    "get_current_admin",
    "get_optional_user",
]
