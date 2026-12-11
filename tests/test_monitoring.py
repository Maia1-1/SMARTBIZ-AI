
from database.connection import SessionLocal
from database.models import Business

from modules.monitoring import get_monitoring_dashboard_data


def test_monitoring():

    db = SessionLocal()

    try:
        business = db.query(Business).filter(
            Business.is_active.is_(True)
        ).first()

        if business is None:
            print("No hay negocios activos registrados.")
            return

        dashboard = get_monitoring_dashboard_data(
            db,
            business.id
        )

        print("=" * 50)
        print("SMARTBIZ AI - MONITOREO FINANCIERO")
        print("=" * 50)

        print("\nESTADISTICAS DE ALERTAS:")
        print(dashboard["alerts"])

        print("\nRESUMEN FINANCIERO:")
        print(dashboard["finances"])

        print("\nALERTAS RECIENTES:")

        for alert in dashboard["recent_alerts"]:
            print(
                alert.id,
                alert.title,
                alert.severity,
                alert.status
            )

        print("\nCONSULTA COMPLETADA.")

    except Exception as error:
        print("ERROR EN EL MONITOREO:")
        print(error)

    finally:
        db.close()


if __name__ == "__main__":
    test_monitoring()

