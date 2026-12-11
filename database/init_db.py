
from sqlalchemy import inspect

from database.connection import engine
from database.models import Base


def create_tables():
    """
    Crea las tablas de SMARTBIZ AI en PostgreSQL.
    """

    try:
        print("=" * 55)
        print("SMARTBIZ AI - INICIALIZACION DE BASE DE DATOS")
        print("=" * 55)

        # Crear las tablas definidas en models.py
        Base.metadata.create_all(bind=engine)

        print("\nTablas creadas o verificadas correctamente.")

        # Consultar las tablas existentes
        inspector = inspect(engine)

        tables = inspector.get_table_names()

        print("\nTABLAS REGISTRADAS EN POSTGRESQL:")
        print("-" * 55)

        for number, table in enumerate(tables, start=1):
            print(f"{number}. {table}")

        print("-" * 55)
        print(f"Total de tablas encontradas: {len(tables)}")
        print("\nSMARTBIZ AI: BASE DE DATOS INICIALIZADA.")

    except Exception as error:
        print("\nERROR AL CREAR LAS TABLAS:")
        print(error)


if __name__ == "__main__":
    create_tables()
