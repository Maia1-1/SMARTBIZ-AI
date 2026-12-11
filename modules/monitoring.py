
from sqlalchemy import func
from sqlalchemy.orm import Session

from database.models import (
    FinancialAlert,
    Income,
    Expense
)


def get_alert_statistics(
    db: Session,
    business_id: int
):
    """
    Obtiene estadisticas de las alertas financieras
    registradas para un negocio.
    """

    total_alerts = db.query(
        func.count(FinancialAlert.id)
    ).filter(
        FinancialAlert.business_id == business_id
    ).scalar() or 0

    pending_alerts = db.query(
        func.count(FinancialAlert.id)
    ).filter(
        FinancialAlert.business_id == business_id,
        FinancialAlert.status == "pendiente"
    ).scalar() or 0

    resolved_alerts = db.query(
        func.count(FinancialAlert.id)
    ).filter(
        FinancialAlert.business_id == business_id,
        FinancialAlert.status == "resuelta"
    ).scalar() or 0

    critical_alerts = db.query(
        func.count(FinancialAlert.id)
    ).filter(
        FinancialAlert.business_id == business_id,
        FinancialAlert.severity == "critica"
    ).scalar() or 0

    high_alerts = db.query(
        func.count(FinancialAlert.id)
    ).filter(
        FinancialAlert.business_id == business_id,
        FinancialAlert.severity == "alta"
    ).scalar() or 0

    return {
        "total_alerts": total_alerts,
        "pending_alerts": pending_alerts,
        "resolved_alerts": resolved_alerts,
        "critical_alerts": critical_alerts,
        "high_alerts": high_alerts
    }


def get_recent_alerts(
    db: Session,
    business_id: int,
    limit: int = 10
):
    """
    Obtiene las alertas mas recientes de un negocio.
    """

    if limit <= 0:
        raise ValueError(
            "El limite debe ser mayor que cero."
        )

    return db.query(FinancialAlert).filter(
        FinancialAlert.business_id == business_id
    ).order_by(
        FinancialAlert.detected_at.desc()
    ).limit(limit).all()


def get_financial_totals(
    db: Session,
    business_id: int
):
    """
    Obtiene los totales historicos de ingresos y egresos.
    """

    total_income = db.query(
        func.coalesce(func.sum(Income.amount), 0)
    ).filter(
        Income.business_id == business_id
    ).scalar()

    total_expenses = db.query(
        func.coalesce(func.sum(Expense.amount), 0)
    ).filter(
        Expense.business_id == business_id
    ).scalar()

    balance = total_income - total_expenses

    return {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "balance": balance
    }


def get_monitoring_dashboard_data(
    db: Session,
    business_id: int
):
    """
    Reune los indicadores principales para
    el futuro panel de monitoreo.
    """

    alert_statistics = get_alert_statistics(
        db,
        business_id
    )

    financial_totals = get_financial_totals(
        db,
        business_id
    )

    recent_alerts = get_recent_alerts(
        db,
        business_id
    )

    return {
        "alerts": alert_statistics,
        "finances": financial_totals,
        "recent_alerts": recent_alerts
    }
