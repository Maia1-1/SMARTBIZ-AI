
import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import URL

# ==========================================
# 1. DIRECTORIO PRINCIPAL DEL PROYECTO
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent


# ==========================================
# 2. CARGAR VARIABLES DE ENTORNO
# ==========================================

ENV_FILE = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_FILE, override=True)


# ==========================================
# 3. INFORMACION GENERAL DE SMARTBIZ AI
# ==========================================

APP_NAME = "SMARTBIZ AI"
APP_VERSION = "1.0.0"

APP_DESCRIPTION = (
    "Plataforma inteligente de gestion empresarial "
    "y seguridad financiera para pequenos negocios."
)


# ==========================================
# 4. CONFIGURACION DE POSTGRESQL
# ==========================================

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "smartbiz_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")


# ==========================================
# 5. CONEXION A LA BASE DE DATOS
# ==========================================

DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME
)


# ==========================================
# 6. DIRECTORIOS DEL PROYECTO
# ==========================================

DATA_DIR = BASE_DIR / "data"
DOCS_DIR = BASE_DIR / "docs"


# ==========================================
# 7. CONFIGURACION REGIONAL
# ==========================================

APP_LANGUAGE = "es"
APP_TIMEZONE = "America/Bogota"
APP_CURRENCY = "COP"
