import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_RAW_PATH = BASE_DIR / "data" / "raw" / "places_moreno_seed.json"
DATA_PROCESSED_DISTANCES_PATH = BASE_DIR / "data" / "processed" / "zone_distances.csv"
SQL_SCHEMA_PATH = BASE_DIR / "data" / "sql" / "01_schema.sql"
SQL_SEED_PATH = BASE_DIR / "data" / "sql" / "02_seed.sql"

load_dotenv(BASE_DIR / ".env")


@dataclass(frozen=True)
class TransportRates:
    bus_short: int = 450      # <= 4 km
    bus_med: int = 520        # > 4 km y <= 9 km
    bus_long: int = 600       # > 9 km
    uber_base: int = 1800     # Bajada de bandera
    uber_km: int = 750        # Valor por km
    uber_max_pax: int = 4     # Capacidad por vehículo


@dataclass(frozen=True)
class PlannerDefaults:
    contingency_rate: float = 0.10  # 10% de reserva para imprevistos
    default_distance_km: float = 6.0


@dataclass(frozen=True)
class DBConfig:
    host: str = os.getenv("PGHOST", "localhost")
    port: int = int(os.getenv("PGPORT", "5432"))
    dbname: str = os.getenv("PGDATABASE", "turismo_moreno")
    user: str = os.getenv("PGUSER", "postgres")
    password: str = os.getenv("PGPASSWORD", "")

    @property
    def dsn(self) -> str:
        return (
            f"host={self.host} port={self.port} dbname={self.dbname} "
            f"user={self.user} password={self.password}"
        )
