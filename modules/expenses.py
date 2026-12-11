
from sqlalchemy.orm import Session
from database.models import Expense, Business


def create_expense(
    db: Session,
    business_id: int,
    amount: float,
    description: str,
    category: str = None,
    expense_date=None
):
    if amount <= 0:
        raise ValueError("El egreso debe ser mayor que cero.")

    if not description or not description.strip():
        raise ValueError("La descripcion del egreso es obligatoria.")

    business = db.query(Business).filter(
        Business.id == business_id,
        Business.is_active.is_(True)
    ).first()

    if business is None:
        raise ValueError("El negocio no existe o esta inactivo.")

    expense = Expense(
        business_id=business_id,
        amount=amount,
        description=description.strip(),
        category=category.strip() if category else None,
        expense_date=expense_date
    )

    try:
        db.add(expense)
        db.commit()
        db.refresh(expense)
        return expense
    except Exception:
        db.rollback()
        raise


def get_all_expenses(
    db: Session,
    business_id: int
):
    return db.query(Expense).filter(
        Expense.business_id == business_id
    ).order_by(Expense.id.desc()).all()


def get_expense_by_id(
    db: Session,
    expense_id: int,
    business_id: int
):
    return db.query(Expense).filter(
        Expense.id == expense_id,
        Expense.business_id == business_id
    ).first()


def delete_expense(
    db: Session,
    expense_id: int,
    business_id: int
):
    expense = get_expense_by_id(
        db,
        expense_id,
        business_id
    )

    if expense is None:
        return False

    try:
        db.delete(expense)
        db.commit()
        return True
    except Exception:
        db.rollback()
        raise
