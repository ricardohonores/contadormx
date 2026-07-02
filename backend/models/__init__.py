"""
Modelos SQLAlchemy de ContadorMX.

Importa todas las clases aqui para que `Base.metadata` las registre
(usado por `Base.metadata.create_all` en app.py y por Alembic via `import models`).
"""

from models.calendar_event import UserReminder
from models.conversation import ChatConversation, ChatMessage
from models.user import User
from models.wizard_session import WizardSession

__all__ = [
    "User",
    "ChatConversation",
    "ChatMessage",
    "WizardSession",
    "UserReminder",
]
