
from database.connection import SessionLocal
from database.models import Business

from modules.automatic_alerts import (
    generate_automatic_financial_alert
)


def test_automatic_alert():

    db = SessionLocal()

    try:
        business = db.query(Business).filter(
            Business.is_active.is_(True)
        ).first()

        if business is None:
            print("No hay negocios activos registrados.")
            return

        financial_summary = {
            "total_income": 1000000,
            "total_expenses": 1500000,
            "balance": -500000,
            "profit_margin": -50
        }

        result = generate_automatic_financial_alert(
            db=db,
            business_id=business.id,
            financial_summary=financial_summary
        )

        print("=" * 50)
        print("SMARTBIZ AI - PRUEBA DE ALERTAS")
        print("=" * 50)
        print("Negocio:", business.id)
        print("Resultado:", result)
        print("=" * 50)

    except Exception as error:
        db.rollback()
        print("ERROR EN LA PRUEBA:")
        print(error)

    finally:
        db.close()


if __name__ == "__main__":
    test_automatic_alert()
