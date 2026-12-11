
from datetime import date
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session

from database.models import Income, Expense, Business


def get_financial_summary(
    db: Session,
    business_id: int,
    start_date: date = None,
    end_date: date = None
):
    """
    Calcula el resumen financiero de un negocio
    durante un periodo determinado.
    """

    business = db.query(Business).filter(
        Business.id == business_id
    ).first()

    if business is None:
        raise ValueError("El negocio no existe.")

    if start_date and end_date and start_date > end_date:
        raise ValueError(
            "La fecha inicial no puede ser posterior a la fecha final."
        )

    income_query = db.query(
        func.coalesce(
            func.sum(Income.amount),
            Decimal("0.00")
        )
    ).filter(
        Income.business_id == business_id
    )

    expense_query = db.query(
        func.coalesce(
            func.sum(Expense.amount),
            Decimal("0.00")
        )
    ).filter(
        Expense.business_id == business_id
    )

    if start_date:
        income_query = income_query.filter(
            Income.income_date >= start_date
        )
        expense_query = expense_query.filter(
            Expense.expense_date >= start_date
        )

    if end_date:
        income_query = income_query.filter(
            Income.income_date <= end_date
        )
        expense_query = expense_query.filter(
            Expense.expense_date <= end_date
        )

    total_income = income_query.scalar()
    total_expenses = expense_query.scalar()

    balance = total_income - total_expenses

    if total_income > 0:
        profit_margin = (
            balance / total_income
        ) * Decimal("100")
    else:
        profit_margin = Decimal("0.00")

    return {
        "business_id": business_id,
        "start_date": start_date,
        "end_date": end_date,
        "total_income": total_income,
        "total_expenses": total_expenses,
        "balance": balance,
        "profit_margin": profit_margin
    }


def get_income_by_category(
    db: Session,
    business_id: int,
    start_date: date = None,
    end_date: date = None
):
    query = db.query(
        Income.category,
        func.sum(Income.amount).label("total")
    ).filter(
        Income.business_id == business_id
    )

    if start_date:
        query = query.filter(
            Income.income_date >= start_date
        )

    if end_date:
        query = query.filter(
            Income.income_date <= end_date
        )

    return query.group_by(
        Income.category
    ).order_by(
        func.sum(Income.amount).desc()
    ).all()


def get_expenses_by_category(
    db: Session,
    business_id: int,
    start_date: date = None,
    end_date: date = None
):
    query = db.query(
        Expense.category,
        func.sum(Expense.amount).label("total")
    ).filter(
        Expense.business_id == business_id
    )

    if start_date:
        query = query.filter(
            Expense.expense_date >= start_date
        )

    if end_date:
        query = query.filter(
            Expense.expense_date <= end_date
        )

    return query.group_by(
        Expense.category
    ).order_by(
        func.sum(Expense.amount).desc()
    ).all()
