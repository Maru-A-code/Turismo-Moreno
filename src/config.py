import os
from dotenv import load_dotenv
load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_NAME = os.getenv("DB_NAME", "turismo_moreno")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("PGPASSWORD", "postgres")

MARGEN_DEFAULT = 0.10
TRANSPORTE_KM = 150.5
