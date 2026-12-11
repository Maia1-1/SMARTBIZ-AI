
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from core.config import DATABASE_URL


# Crear motor de conexión
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
    echo=False
)

# Crear fábrica de sesiones
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


def test_connection():
    """
    Comprueba la conexión con PostgreSQL.
    """

    try:
        with engine.connect() as connection:

            result = connection.execute(
                text("SELECT version();")
            )

            version = result.scalar()

            print("=" * 50)
            print("SMARTBIZ AI")
            print("CONEXIÓN EXITOSA")
            print("=" * 50)
            print("Servidor PostgreSQL:")
            print(version)
            print("=" * 50)

            return True

    except Exception as error:

        print("ERROR DE CONEXIÓN")
        print(error)

        return False


def get_db():
    """
    Proporciona una sesión de base de datos.
    """

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()
