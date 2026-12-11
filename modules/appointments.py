
from datetime import timedelta

from sqlalchemy.orm import Session

from database.models import (
    Appointment,
    Business,
    Customer,
    Employee,
    Service
)


def validate_appointment(
    db: Session,
    business_id: int,
    customer_id: int,
    service_id: int,
    employee_id: int,
    scheduled_at
):
    business = db.query(Business).filter(
        Business.id == business_id,
        Business.is_active.is_(True)
    ).first()

    if business is None:
        raise ValueError("El negocio no existe o esta inactivo.")

    customer = db.query(Customer).filter(
        Customer.id == customer_id,
        Customer.business_id == business_id
    ).first()

    if customer is None:
        raise ValueError("El cliente no pertenece a este negocio.")

    service = db.query(Service).filter(
        Service.id == service_id,
        Service.business_id == business_id,
        Service.is_active.is_(True)
    ).first()

    if service is None:
        raise ValueError("El servicio no existe o esta inactivo.")

    employee = db.query(Employee).filter(
        Employee.id == employee_id,
        Employee.business_id == business_id,
        Employee.is_active.is_(True)
    ).first()

    if employee is None:
        raise ValueError("El empleado no existe o esta inactivo.")

    if scheduled_at is None:
        raise ValueError("La fecha y hora de la cita son obligatorias.")

    end_at = scheduled_at + timedelta(
        minutes=service.duration_minutes
    )

    return service, end_at


def check_employee_availability(
    db: Session,
    business_id: int,
    employee_id: int,
    scheduled_at,
    end_at,
    exclude_appointment_id=None
):
    query = db.query(Appointment).filter(
        Appointment.business_id == business_id,
        Appointment.employee_id == employee_id,
        Appointment.status != "cancelada"
    )

    if exclude_appointment_id is not None:
        query = query.filter(
            Appointment.id != exclude_appointment_id
        )

    appointments = query.all()

    for appointment in appointments:
        existing_service = db.query(Service).filter(
            Service.id == appointment.service_id,
            Service.business_id == business_id
        ).first()

        if existing_service is None:
            continue

        existing_end = appointment.scheduled_at + timedelta(
            minutes=existing_service.duration_minutes
        )

        if scheduled_at < existing_end and end_at > appointment.scheduled_at:
            return False

    return True


def create_appointment(
    db: Session,
    business_id: int,
    customer_id: int,
    service_id: int,
    employee_id: int,
    scheduled_at,
    notes=None
):
    service, end_at = validate_appointment(
        db,
        business_id,
        customer_id,
        service_id,
        employee_id,
        scheduled_at
    )

    available = check_employee_availability(
        db,
        business_id,
        employee_id,
        scheduled_at,
        end_at
    )

    if not available:
        raise ValueError(
            "El empleado ya tiene una cita en ese horario."
        )

    appointment = Appointment(
        business_id=business_id,
        customer_id=customer_id,
        service_id=service_id,
        employee_id=employee_id,
        scheduled_at=scheduled_at,
        status="pendiente",
        total_price=service.price,
        notes=notes.strip() if notes else None
    )

    try:
        db.add(appointment)
        db.commit()
        db.refresh(appointment)
        return appointment
    except Exception:
        db.rollback()
        raise


def get_all_appointments(
    db: Session,
    business_id: int,
    status=None
):
    query = db.query(Appointment).filter(
        Appointment.business_id == business_id
    )

    if status:
        query = query.filter(
            Appointment.status == status
        )

    return query.order_by(
        Appointment.scheduled_at.asc()
    ).all()


def get_appointment_by_id(
    db: Session,
    appointment_id: int,
    business_id: int
):
    return db.query(Appointment).filter(
        Appointment.id == appointment_id,
        Appointment.business_id == business_id
    ).first()


def update_appointment(
    db: Session,
    appointment_id: int,
    business_id: int,
    **data
):
    appointment = get_appointment_by_id(
        db,
        appointment_id,
        business_id
    )

    if appointment is None:
        return None

    allowed_fields = {
        "customer_id",
        "service_id",
        "employee_id",
        "scheduled_at",
        "notes"
    }

    new_customer_id = data.get(
        "customer_id",
        appointment.customer_id
    )
    new_service_id = data.get(
        "service_id",
        appointment.service_id
    )
    new_employee_id = data.get(
        "employee_id",
        appointment.employee_id
    )
    new_scheduled_at = data.get(
        "scheduled_at",
        appointment.scheduled_at
    )

    service, end_at = validate_appointment(
        db,
        business_id,
        new_customer_id,
        new_service_id,
        new_employee_id,
        new_scheduled_at
    )

    for field, value in data.items():
        if field not in allowed_fields:
            raise ValueError(
                f"No se permite modificar el campo: {field}"
            )

        if field == "notes":
            value = value.strip() if value else None

        setattr(appointment, field, value)

    appointment.total_price = service.price

    available = check_employee_availability(
        db,
        business_id,
        new_employee_id,
        new_scheduled_at,
        end_at,
        exclude_appointment_id=appointment_id
    )

    if not available:
        db.rollback()
        raise ValueError(
            "El empleado ya tiene una cita en ese horario."
        )

    try:
        db.commit()
        db.refresh(appointment)
        return appointment
    except Exception:
        db.rollback()
        raise


def cancel_appointment(
    db: Session,
    appointment_id: int,
    business_id: int
):
    appointment = get_appointment_by_id(
        db,
        appointment_id,
        business_id
    )

    if appointment is None:
        return False

    appointment.status = "cancelada"

    try:
        db.commit()
        return True
    except Exception:
        db.rollback()
        raise


def update_appointment_status(
    db: Session,
    appointment_id: int,
    business_id: int,
    new_status: str
):
    allowed_statuses = {
        "pendiente",
        "confirmada",
        "completada",
        "cancelada"
    }

    if new_status not in allowed_statuses:
        raise ValueError("El estado indicado no es valido.")

    appointment = get_appointment_by_id(
        db,
        appointment_id,
        business_id
    )

    if appointment is None:
        return None

    appointment.status = new_status

    try:
        db.commit()
        db.refresh(appointment)
        return appointment
    except Exception:
        db.rollback()
        raise
