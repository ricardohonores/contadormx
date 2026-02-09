"""
Seed de datos fiscales para la base de datos PostgreSQL.

Carga los eventos fiscales 2026, dias inhabiles y periodos vacacionales
del SAT en la tabla fiscal_events para consultas rapidas.

Uso:
    python scripts/seed_fiscal_data.py
"""

import sys
from pathlib import Path

# Agregar backend al path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from sqlalchemy.orm import Session

from config import settings
from database.config import SessionLocal, engine
from database.base import Base
from fiscal_data.calendar_dates_2026 import (
    DECLARACIONES_ANUALES_2026,
    DECLARACIONES_MENSUALES_2026,
    DIAS_INHABILES_2026,
    OTRAS_OBLIGACIONES_2026,
    PAGOS_IMSS_2026,
)
from models.calendar_event import FiscalEvent

# Importar todos los modelos para create_all
import models  # noqa: F401


def seed_fiscal_events(db: Session) -> int:
    """Carga eventos fiscales 2026 en la BD."""
    count = 0

    # Limpiar eventos existentes del ano 2026
    db.query(FiscalEvent).filter(
        FiscalEvent.year == 2026
    ).delete()
    db.commit()

    # Declaraciones mensuales
    for decl in DECLARACIONES_MENSUALES_2026:
        event = FiscalEvent(
            titulo=f"Declaracion mensual ISR/IVA - {decl['periodo']}",
            descripcion=(
                f"Presentar declaracion provisional de ISR e IVA "
                f"correspondiente a {decl['periodo']}"
            ),
            fecha=decl["fecha"],
            year=2026,
            month=decl["fecha"].month,
            tipo=decl["tipo"],
            regimenes_aplica=["626", "612", "601", "606", "625", "620"],
            tipo_persona="ambos",
            obligatorio=True,
        )
        db.add(event)
        count += 1

    # Declaraciones anuales
    for decl in DECLARACIONES_ANUALES_2026:
        event = FiscalEvent(
            titulo=decl["titulo"],
            descripcion=f"Fecha limite: {decl['fecha'].strftime('%d/%m/%Y')}",
            fecha=decl["fecha"],
            year=2026,
            month=decl["fecha"].month,
            tipo=decl["tipo"],
            regimenes_aplica=decl["regimenes"],
            tipo_persona=decl["tipo_persona"],
            obligatorio=True,
        )
        db.add(event)
        count += 1

    # Pagos IMSS
    for pago in PAGOS_IMSS_2026:
        event = FiscalEvent(
            titulo=f"Pago cuotas IMSS - {pago['periodo']}",
            descripcion=(
                f"Fecha limite de pago de cuotas obrero-patronales "
                f"correspondientes a {pago['periodo']}"
            ),
            fecha=pago["fecha"],
            year=2026,
            month=pago["fecha"].month,
            tipo=pago["tipo"],
            regimenes_aplica=["601", "612", "626", "620"],
            tipo_persona="ambos",
            obligatorio=True,
        )
        db.add(event)
        count += 1

    # Otras obligaciones
    for oblig in OTRAS_OBLIGACIONES_2026:
        event = FiscalEvent(
            titulo=oblig["titulo"],
            descripcion="",
            fecha=oblig["fecha"],
            year=2026,
            month=oblig["fecha"].month,
            tipo=oblig["tipo"],
            regimenes_aplica=oblig["regimenes"],
            tipo_persona=oblig.get("tipo_persona", "ambos"),
            obligatorio=True,
        )
        db.add(event)
        count += 1

    # Dias inhabiles como eventos informativos
    for dia in DIAS_INHABILES_2026:
        event = FiscalEvent(
            titulo=f"Dia inhabil SAT",
            descripcion="Oficinas del SAT cerradas. No corren plazos legales.",
            fecha=dia,
            year=2026,
            month=dia.month,
            tipo="dia_inhabil",
            regimenes_aplica=[],
            tipo_persona="ambos",
            obligatorio=False,
        )
        db.add(event)
        count += 1

    db.commit()
    return count


def main():
    """Ejecuta el seed de datos fiscales."""
    print(f"Conectando a: {settings.DATABASE_URL}")

    # Crear tablas si no existen
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        count = seed_fiscal_events(db)
        print(f"Seed completado: {count} eventos fiscales cargados para 2026.")
    except Exception as e:
        print(f"Error durante el seed: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
