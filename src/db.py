from contextlib import contextmanager
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import psycopg
from psycopg.rows import dict_row
from src.config import DBConfig


@contextmanager
def get_connection(config: Optional[DBConfig] = None):
    cfg = config or DBConfig()
    conn = psycopg.connect(cfg.dsn, row_factory=dict_row)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def execute_sql_file(sql_path: Path, config: Optional[DBConfig] = None) -> None:
    sql_content = sql_path.read_text(encoding="utf-8")
    with get_connection(config) as conn:
        with conn.cursor() as cur:
            cur.execute(sql_content)


def fetch_active_places(config: Optional[DBConfig] = None) -> List[Dict[str, Any]]:
    query = """
        SELECT
            p.place_id AS id,
            p.name,
            z.name AS zone,
            p.category,
            p.price_per_person,
            p.description,
            p.buses,
            p.maps_url,
            p.photo_key
        FROM places p
        JOIN zones z ON p.zone_id = z.zone_id
        WHERE p.is_active = TRUE
        ORDER BY p.category, p.price_per_person ASC, p.name ASC;
    """
    with get_connection(config) as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            return list(cur.fetchall())


def fetch_zone_distances(config: Optional[DBConfig] = None) -> Dict[Tuple[str, str], float]:
    query = """
        SELECT
            o.name AS origin,
            d.name AS destination,
            zd.distance_km::float AS distance_km
        FROM zone_distances zd
        JOIN zones o ON zd.origin_zone_id = o.zone_id
        JOIN zones d ON zd.destination_zone_id = d.zone_id;
    """
    distances: Dict[Tuple[str, str], float] = {}
    with get_connection(config) as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            for row in cur.fetchall():
                distances[(row["origin"], row["destination"])] = float(row["distance_km"])
    return distances


def log_simulation_run(
    budget_ars: int,
    people_count: int,
    origin_zone: str,
    transport_mode: str,
    contingency_rate: float,
    selected_plan_title: Optional[str],
    estimated_total_ars: Optional[int],
    config: Optional[DBConfig] = None,
) -> int:
    query = """
        INSERT INTO simulation_runs (
            budget_ars,
            people_count,
            origin_zone_id,
            transport_mode,
            contingency_rate,
            selected_plan_title,
            estimated_total_ars
        )
        SELECT
            %s, %s, z.zone_id, %s, %s, %s, %s
        FROM zones z
        WHERE z.name = %s
        RETURNING run_id;
    """
    with get_connection(config) as conn:
        with conn.cursor() as cur:
            cur.execute(
                query,
                (
                    budget_ars,
                    people_count,
                    transport_mode,
                    contingency_rate,
                    selected_plan_title,
                    estimated_total_ars,
                    origin_zone,
                ),
            )
            row = cur.fetchone()
            return int(row["run_id"]) if row else -1
