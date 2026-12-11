
from sqlalchemy.orm import Session

from database.models import Employee, Business


# ==========================================
# SMARTBIZ AI - GESTION DE EMPLEADOS
# ==========================================


def create_employee(
    db: Session,
    business_id: int,
    full_name: str,
    phone: str = None,
    position: str = None
):
    """Registrar un empleado en un negocio."""

    if not full_name or not full_name.strip():
        raise ValueError("El nombre del empleado es obligatorio.")

    # Verificar que el negocio exista y este activo
    business = db.query(Business).filter(
        Business.id == business_id,
        Business.is_active.is_(True)
    ).first()

    if business is None:
        raise ValueError("El negocio no existe o esta inactivo.")

    employee = Employee(
        business_id=business_id,
        full_name=full_name.strip(),
        phone=phone.strip() if phone else None,
        position=position.strip() if position else None,
        is_active=True
    )

    try:
        db.add(employee)
        db.commit()
        db.refresh(employee)

        return employee

    except Exception:
        db.rollback()
        raise


def get_all_employees(
    db: Session,
    business_id: int,
    active_only: bool = True
):
    """Consultar empleados de un negocio."""

    query = db.query(Employee).filter(
        Employee.business_id == business_id
    )

    if active_only:
        query = query.filter(
            Employee.is_active.is_(True)
        )

    return query.order_by(Employee.id.desc()).all()


def get_employee_by_id(
    db: Session,
    employee_id: int,
    business_id: int
):
    """Buscar un empleado dentro de un negocio."""

    return db.query(Employee).filter(
        Employee.id == employee_id,
        Employee.business_id == business_id
    ).first()


def update_employee(
    db: Session,
    employee_id: int,
    business_id: int,
    **data
):
    """Actualizar informacion de un empleado."""

    employee = get_employee_by_id(
        db, employee_id, business_id
    )

    if employee is None:
        return None

    allowed_fields = {
        "full_name",
        "phone",
        "position"
    }

    for field, value in data.items():

        if field not in allowed_fields:
            raise ValueError(
                f"No se permite modificar el campo: {field}"
            )

        if field == "full_name":
            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    "El nombre no puede estar vacio."
                )
            value = value.strip()

        elif field in {"phone", "position"}:
            value = value.strip() if value else None

        setattr(employee, field, value)

    try:
        db.commit()
        db.refresh(employee)

        return employee

    except Exception:
        db.rollback()
        raise


def deactivate_employee(
    db: Session,
    employee_id: int,
    business_id: int
):
    """Desactivar un empleado sin eliminar su historial."""

    employee = get_employee_by_id(
        db, employee_id, business_id
    )

    if employee is None:
        return False

    employee.is_active = False

    try:
        db.commit()
        return True

    except Exception:
        db.rollback()
        raise


# ==========================================
# FIN DEL MODULO DE EMPLEADOS
# ==========================================
