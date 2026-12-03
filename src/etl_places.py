import csv
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple
from src.config import (
    DATA_PROCESSED_DISTANCES_PATH,
    DATA_RAW_PATH,
    SQL_SCHEMA_PATH,
)
from src.db import execute_sql_file, get_connection

VALID_CATEGORIES = {"plaza", "museo", "comida"}
VALID_ZONES = {
    "Centro",
    "Paso del Rey",
    "La Reja / Los Robles",
    "Francisco Álvarez",
    "Trujui",
}


def validate_place_record(record: Dict[str, Any]) -> Dict[str, Any]:
    required_fields = {"id", "name", "zone", "category", "price_per_person", "description"}
    missing = required_fields - set(record.keys())
    if missing:
        raise ValueError(f"Registro incompleto ({record.get('id')}): faltan {missing}")

    zone = record["zone"].strip()
    if zone not in VALID_ZONES:
        raise ValueError(f"Zona inválida '{zone}' en lugar '{record['id']}'")

    category = record["category"].strip().lower()
    if category not in VALID_CATEGORIES:
        raise ValueError(f"Categoría inválida '{category}' en lugar '{record['id']}'")

    price = int(record["price_per_person"])
    if price < 0:
        raise ValueError(f"Precio negativo ({price}) en lugar '{record['id']}'")

    return {
        "id": record["id"].strip(),
        "name": record["name"].strip(),
        "zone": zone,
        "category": category,
        "price_per_person": price,
        "description": record["description"].strip(),
        "buses": (record.get("buses") or "").strip(),
        "maps_url": (record.get("maps_url") or "").strip(),
        "photo_key": (record.get("photo_key") or "").strip(),
    }


def load_and_validate_places(json_path: Path = DATA_RAW_PATH) -> List[Dict[str, Any]]:
    raw_data = json.loads(json_path.read_text(encoding="utf-8"))
    seen_ids = set()
    cleaned: List[Dict[str, Any]] = []

    for item in raw_data:
        clean_item = validate_place_record(item)
        if clean_item["id"] in seen_ids:
            raise ValueError(f"ID duplicado en seed JSON: {clean_item['id']}")
        seen_ids.add(clean_item["id"])
        cleaned.append(clean_item)

    return cleaned


def load_and_validate_distances(
    csv_path: Path = DATA_PROCESSED_DISTANCES_PATH,
) -> List[Tuple[str, str, float]]:
    if not csv_path.exists():
        return []

    rows: List[Tuple[str, str, float]] = []
    with csv_path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            origin = row["origin"].strip()
            dest = row["destination"].strip()
            km = float(row["distance_km"])
            if origin not in VALID_ZONES or dest not in VALID_ZONES:
                raise ValueError(f"Zona desconocida en CSV: {origin} -> {dest}")
            if km <= 0:
                raise ValueError(f"Distancia no positiva ({km}) entre {origin} y {dest}")
            rows.append((origin, dest, km))
    return rows


def run_etl(reset_schema: bool = False) -> None:
    if reset_schema:
        execute_sql_file(SQL_SCHEMA_PATH)

    places = load_and_validate_places()
    distances = load_and_validate_distances()

    with get_connection() as conn:
        with conn.cursor() as cur:
            for z in sorted(VALID_ZONES):
                cur.execute(
                    "INSERT INTO zones (name) VALUES (%s) ON CONFLICT (name) DO NOTHING;",
                    (z,),
                )

            for origin, dest, km in distances:
                cur.execute(
                    """
                    INSERT INTO zone_distances (origin_zone_id, destination_zone_id, distance_km)
                    SELECT o.zone_id, d.zone_id, %s
                    FROM zones o, zones d
                    WHERE o.name = %s AND d.name = %s
                    ON CONFLICT (origin_zone_id, destination_zone_id)
                    DO UPDATE SET distance_km = EXCLUDED.distance_km;
                    """,
                    (km, origin, dest),
                )

            for p in places:
                cur.execute(
                    """
                    INSERT INTO places (
                        place_id, name, zone_id, category, price_per_person,
                        description, buses, maps_url, photo_key
                    )
                    SELECT
                        %s, %s, z.zone_id, %s, %s, %s, %s, %s, %s
                    FROM zones z
                    WHERE z.name = %s
                    ON CONFLICT (place_id) DO UPDATE SET
                        name = EXCLUDED.name,
                        zone_id = EXCLUDED.zone_id,
                        category = EXCLUDED.category,
                        price_per_person = EXCLUDED.price_per_person,
                        description = EXCLUDED.description,
                        buses = EXCLUDED.buses,
                        maps_url = EXCLUDED.maps_url,
                        photo_key = EXCLUDED.photo_key,
                        updated_at = NOW();
                    """,
                    (
                        p["id"],
                        p["name"],
                        p["category"],
                        p["price_per_person"],
                        p["description"],
                        p["buses"],
                        p["maps_url"],
                        p["photo_key"],
                        p["zone"],
                    ),
                )

    print(f"ETL finalizado OK: {len(places)} lugares y {len(distances)} tramos cargados.")


if __name__ == "__main__":
    run_etl(reset_schema=True)
