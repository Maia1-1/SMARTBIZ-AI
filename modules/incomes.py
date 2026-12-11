
from sqlalchemy.orm import Session
from database.models import Income, Business


def create_income(
    db: Session,
    business_id: int,
    amount: float,
    description: str,
    category: str = None,
    income_date=None
):
    if amount <= 0:
        raise ValueError("El ingreso debe ser mayor que cero.")

    if not description or not description.strip():
        raise ValueError("La descripcion del ingreso es obligatoria.")

    business = db.query(Business).filter(
        Business.id == business_id,
        Business.is_active.is_(True)
    ).first()

    if business is None:
        raise ValueError("El negocio no existe o esta inactivo.")

    income = Income(
        business_id=business_id,
        amount=amount,
        description=description.strip(),
        category=category.strip() if category else None,
        income_date=income_date
    )

    try:
        db.add(income)
        db.commit()
        db.refresh(income)
        return income
    except Exception:
        db.rollback()
        raise


def get_all_incomes(
    db: Session,
    business_id: int
):
    return db.query(Income).filter(
        Income.business_id == business_id
    ).order_by(Income.id.desc()).all()


def get_income_by_id(
    db: Session,
    income_id: int,
    business_id: int
):
    return db.query(Income).filter(
        Income.id == income_id,
        Income.business_id == business_id
    ).first()


def delete_income(
    db: Session,
    income_id: int,
    business_id: int
):
    income = get_income_by_id(
        db,
        income_id,
        business_id
    )

    if income is None:
        return False

    try:
        db.delete(income)
        db.commit()
        return True
    except Exception:
        db.rollback()
        raise
