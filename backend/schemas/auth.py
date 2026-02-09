from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    nombre: str = Field(..., min_length=2, max_length=100)
    tipo_persona: str = Field(..., pattern="^(fisica|moral)$")
    regimen_fiscal: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "example": {
                "email": "juan@ejemplo.com",
                "password": "mi_password_seguro",
                "nombre": "Juan Perez",
                "tipo_persona": "fisica",
                "regimen_fiscal": "626",
            }
        }
    }


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class RefreshRequest(BaseModel):
    refresh_token: str


class UserProfileResponse(BaseModel):
    id: str
    email: str
    nombre: str
    tipo_persona: str
    regimen_fiscal: Optional[str] = None
    rfc: Optional[str] = None
    giro: Optional[str] = None
    num_empleados: int = 0
    role: str
    created_at: datetime

    model_config = {"from_attributes": True}
