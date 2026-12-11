
from datetime import datetime

from sqlalchemy.orm import Session

from database.models import FinancialAlert, Business


# ==========================================
# SMARTBIZ AI - ALERTAS FINANCIERAS
# ==========================================


SEVERITIES = {
    "baja",
    "media",
    "alta",
    "critica"
}

ALERT_STATUSES = {
    "pendiente",
    "en_revision",
    "resuelta"
}


def create_financial_alert(
    db: Session,
    business_id: int,
    alert_type: str,
    severity: str,
    title: str,
    description: str,
    extra_data: dict = None
):
    """Registrar una alerta financiera."""

    if not alert_type or not alert_type.strip():
        raise ValueError("El tipo de alerta es obligatorio.")

    if not title or not title.strip():
        raise ValueError("El titulo de la alerta es obligatorio.")

    if not description or not description.strip():
        raise ValueError("La descripcion es obligatoria.")

    severity = severity.strip().lower()

    if severity not in SEVERITIES:
        raise ValueError(
            "La severidad debe ser: baja, media, alta o critica."
        )

    business = db.query(Business).filter(
        Business.id == business_id,
        Business.is_active.is_(True)
    ).first()

    if business is None:
        raise ValueError("El negocio no existe o esta inactivo.")

    alert = FinancialAlert(
        business_id=business_id,
        alert_type=alert_type.strip(),
        severity=severity,
        title=title.strip(),
        description=description.strip(),
        status="pendiente",
        extra_data=extra_data or {},
        detected_at=datetime.now()
    )

    try:
        db.add(alert)
        db.commit()
        db.refresh(alert)
        return alert

    except Exception:
        db.rollback()
        raise


def get_all_financial_alerts(
    db: Session,
    business_id: int,
    status: str = None,
    severity: str = None
):
    """Consultar las alertas de un negocio."""

    query = db.query(FinancialAlert).filter(
        FinancialAlert.business_id == business_id
    )

    if status:
        status = status.strip().lower()

        if status not in ALERT_STATUSES:
            raise ValueError("El estado de la alerta no es valido.")

        query = query.filter(
            FinancialAlert.status == status
        )

    if severity:
        severity = severity.strip().lower()

        if severity not in SEVERITIES:
            raise ValueError("La severidad no es valida.")

        query = query.filter(
            FinancialAlert.severity == severity
        )

    return query.order_by(
        FinancialAlert.detected_at.desc()
    ).all()


def get_financial_alert_by_id(
    db: Session,
    alert_id: int,
    business_id: int
):
    """Buscar una alerta por su identificador."""

    return db.query(FinancialAlert).filter(
        FinancialAlert.id == alert_id,
        FinancialAlert.business_id == business_id
    ).first()


def update_financial_alert_status(
    db: Session,
    alert_id: int,
    business_id: int,
    new_status: str
):
    """Actualizar el estado de una alerta."""

    new_status = new_status.strip().lower()

    if new_status not in ALERT_STATUSES:
        raise ValueError("El estado indicado no es valido.")

    alert = get_financial_alert_by_id(
        db,
        alert_id,
        business_id
    )

    if alert is None:
        return None

    alert.status = new_status

    if new_status == "resuelta":
        alert.resolved_at = datetime.now()
    else:
        alert.resolved_at = None

    try:
        db.commit()
        db.refresh(alert)
        return alert

    except Exception:
        db.rollback()
        raise


def resolve_financial_alert(
    db: Session,
    alert_id: int,
    business_id: int
):
    """Marcar una alerta como resuelta."""

    return update_financial_alert_status(
        db,
        alert_id,
        business_id,
        "resuelta"
    )
