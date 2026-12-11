
from sqlalchemy.orm import Session

from database.models import Customer, Business


# ==========================================
# SMARTBIZ AI - GESTION DE CLIENTES
# ==========================================


def create_customer(
    db: Session,
    business_id: int,
    full_name: str,
    phone: str,
    email: str = None,
    notes: str = None
):
    """Registrar un cliente en un negocio."""

    if not full_name or not full_name.strip():
        raise ValueError("El nombre del cliente es obligatorio.")

    if not phone or not phone.strip():
        raise ValueError("El telefono del cliente es obligatorio.")

    # Verificar que el negocio exista y este activo
    business = db.query(Business).filter(
        Business.id == business_id,
        Business.is_active.is_(True)
    ).first()

    if business is None:
        raise ValueError("El negocio no existe o esta inactivo.")

    customer = Customer(
        business_id=business_id,
        full_name=full_name.strip(),
        phone=phone.strip(),
        email=email.strip() if email else None,
        notes=notes.strip() if notes else None
    )

    try:
        db.add(customer)
        db.commit()
        db.refresh(customer)

        return customer

    except Exception:
        db.rollback()
        raise


def get_all_customers(db: Session, business_id: int):
    """Consultar clientes de un negocio."""

    return db.query(Customer).filter(
        Customer.business_id == business_id
    ).order_by(Customer.id.desc()).all()


def get_customer_by_id(
    db: Session,
    customer_id: int,
    business_id: int
):
    """Buscar un cliente dentro de un negocio."""

    return db.query(Customer).filter(
        Customer.id == customer_id,
        Customer.business_id == business_id
    ).first()


def update_customer(
    db: Session,
    customer_id: int,
    business_id: int,
    **data
):
    """Actualizar informacion de un cliente."""

    customer = get_customer_by_id(
        db, customer_id, business_id
    )

    if customer is None:
        return None

    allowed_fields = {
        "full_name",
        "phone",
        "email",
        "notes"
    }

    for field, value in data.items():

        if field not in allowed_fields:
            raise ValueError(
                f"No se permite modificar el campo: {field}"
            )

        if field in {"full_name", "phone"}:
            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    f"El campo {field} no puede estar vacio."
                )
            value = value.strip()

        elif field in {"email", "notes"}:
            value = value.strip() if value else None

        setattr(customer, field, value)

    try:
        db.commit()
        db.refresh(customer)

        return customer

    except Exception:
        db.rollback()
        raise


def delete_customer(
    db: Session,
    customer_id: int,
    business_id: int
):
    """Eliminar un cliente de un negocio."""

    customer = get_customer_by_id(
        db, customer_id, business_id
    )

    if customer is None:
        return False

    try:
        db.delete(customer)
        db.commit()

        return True

    except Exception:
        db.rollback()
        raise


# ==========================================
# FIN DEL MODULO DE CLIENTES
# ==========================================
