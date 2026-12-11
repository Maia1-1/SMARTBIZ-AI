
from sqlalchemy.orm import Session

from database.models import Business


# ==========================================
# SMARTBIZ AI - GESTION DE NEGOCIOS
# ==========================================


def create_business(
    db: Session,
    business_name: str,
    sector: str,
    phone: str = None,
    email: str = None,
    address: str = None,
    currency: str = "COP"
):
    """Registrar un nuevo negocio."""

    if not business_name or not business_name.strip():
        raise ValueError("El nombre del negocio es obligatorio.")

    if not sector or not sector.strip():
        raise ValueError("El sector del negocio es obligatorio.")

    business = Business(
        business_name=business_name.strip(),
        sector=sector.strip(),
        phone=phone,
        email=email,
        address=address,
        currency=currency,
        is_active=True
    )

    try:
        db.add(business)
        db.commit()
        db.refresh(business)

        return business

    except Exception:
        db.rollback()
        raise


def get_all_businesses(db: Session, active_only: bool = True):
    """Consultar los negocios registrados."""

    query = db.query(Business)

    if active_only:
        query = query.filter(Business.is_active.is_(True))

    return query.order_by(Business.id.desc()).all()


def get_business_by_id(db: Session, business_id: int):
    """Buscar un negocio por su identificador."""

    return db.query(Business).filter(
        Business.id == business_id
    ).first()


def update_business(db: Session, business_id: int, **data):
    """Actualizar la informacion de un negocio."""

    business = get_business_by_id(db, business_id)

    if business is None:
        return None

    allowed_fields = {
        "business_name",
        "sector",
        "phone",
        "email",
        "address",
        "currency"
    }

    for field, value in data.items():

        if field not in allowed_fields:
            raise ValueError(
                f"No se permite modificar el campo: {field}"
            )

        if field in {"business_name", "sector"}:
            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    f"El campo {field} no puede estar vacio."
                )
            value = value.strip()

        setattr(business, field, value)

    try:
        db.commit()
        db.refresh(business)

        return business

    except Exception:
        db.rollback()
        raise


def deactivate_business(db: Session, business_id: int):
    """Desactivar un negocio sin eliminar su historial."""

    business = get_business_by_id(db, business_id)

    if business is None:
        return False

    business.is_active = False

    try:
        db.commit()
        return True

    except Exception:
        db.rollback()
        raise


# ==========================================
# FIN DEL MODULO DE NEGOCIOS
# ==========================================
