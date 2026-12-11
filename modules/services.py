
from sqlalchemy.orm import Session

from database.models import Service, Business


# ==========================================
# SMARTBIZ AI - GESTION DE SERVICIOS
# ==========================================


def create_service(
    db: Session,
    business_id: int,
    service_name: str,
    price: float,
    duration_minutes: int = 60,
    category: str = None,
    description: str = None
):
    """Registrar un servicio para un negocio."""

    if not service_name or not service_name.strip():
        raise ValueError("El nombre del servicio es obligatorio.")

    if price < 0:
        raise ValueError("El precio no puede ser negativo.")

    if duration_minutes <= 0:
        raise ValueError("La duracion debe ser mayor que cero.")

    business = db.query(Business).filter(
        Business.id == business_id,
        Business.is_active.is_(True)
    ).first()

    if business is None:
        raise ValueError("El negocio no existe o esta inactivo.")

    service = Service(
        business_id=business_id,
        service_name=service_name.strip(),
        price=price,
        duration_minutes=duration_minutes,
        category=category.strip() if category else None,
        description=description.strip() if description else None,
        is_active=True
    )

    try:
        db.add(service)
        db.commit()
        db.refresh(service)

        return service

    except Exception:
        db.rollback()
        raise


def get_all_services(
    db: Session,
    business_id: int,
    active_only: bool = True
):
    """Consultar servicios de un negocio."""

    query = db.query(Service).filter(
        Service.business_id == business_id
    )

    if active_only:
        query = query.filter(Service.is_active.is_(True))

    return query.order_by(Service.id.desc()).all()


def get_service_by_id(
    db: Session,
    service_id: int,
    business_id: int
):
    """Buscar un servicio dentro de un negocio."""

    return db.query(Service).filter(
        Service.id == service_id,
        Service.business_id == business_id
    ).first()


def update_service(
    db: Session,
    service_id: int,
    business_id: int,
    **data
):
    """Actualizar informacion de un servicio."""

    service = get_service_by_id(
        db, service_id, business_id
    )

    if service is None:
        return None

    allowed_fields = {
        "service_name",
        "price",
        "duration_minutes",
        "category",
        "description"
    }

    for field, value in data.items():

        if field not in allowed_fields:
            raise ValueError(
                f"No se permite modificar el campo: {field}"
            )

        if field == "service_name":
            if not isinstance(value, str) or not value.strip():
                raise ValueError("El nombre no puede estar vacio.")
            value = value.strip()

        elif field == "price":
            if value < 0:
                raise ValueError("El precio no puede ser negativo.")

        elif field == "duration_minutes":
            if value <= 0:
                raise ValueError("La duracion debe ser positiva.")

        elif field in {"category", "description"}:
            value = value.strip() if value else None

        setattr(service, field, value)

    try:
        db.commit()
        db.refresh(service)

        return service

    except Exception:
        db.rollback()
        raise


def deactivate_service(
    db: Session,
    service_id: int,
    business_id: int
):
    """Desactivar un servicio sin eliminar su historial."""

    service = get_service_by_id(
        db, service_id, business_id
    )

    if service is None:
        return False

    service.is_active = False

    try:
        db.commit()
        return True

    except Exception:
        db.rollback()
        raise


# ==========================================
# FIN DEL MODULO DE SERVICIOS
# ==========================================
