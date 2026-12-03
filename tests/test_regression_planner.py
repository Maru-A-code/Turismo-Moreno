import json
from pathlib import Path
import pytest

from src.config import DATA_RAW_PATH, PlannerDefaults, TransportRates
from src.etl_places import load_and_validate_places
from src.planner_core import (
    DEFAULT_ZONE_DISTANCES,
    calc_trip_cost,
    compute_budget_breakdown,
    generate_plans,
    get_distance_km,
)


@pytest.fixture(scope="module")
def seed_places() -> list[dict]:
    return load_and_validate_places(DATA_RAW_PATH)


def test_seed_json_exists_and_valid(seed_places):
    """Verifica que el dataset semilla exista y pase las validaciones base."""
    assert DATA_RAW_PATH.exists()
    assert len(seed_places) >= 12
    for place in seed_places:
        assert place["price_per_person"] >= 0
        assert place["category"] in {"plaza", "museo", "comida"}


def test_regression_budget_contingency_reserve():
    """Regresión del desglose del 10% de reserva por imprevistos."""
    breakdown = compute_budget_breakdown(25000, contingency_rate=PlannerDefaults.contingency_rate)
    assert breakdown["total_budget"] == 25000
    assert breakdown["contingency_reserve"] == 2500
    assert breakdown["usable_budget"] == 22500


def test_regression_distance_and_transport_costs(seed_places):
    """
    Regresión de distancias y costos de transporte (ida y vuelta)
    para 2 personas desde Centro hacia Dique Ing. Roggero (La Reja / Los Robles).
    """
    km = get_distance_km("Centro", "La Reja / Los Robles", DEFAULT_ZONE_DISTANCES)
    assert km == 9.5

    dique = next(p for p in seed_places if p["id"] == "dique-roggero")
    stops = [dique]
    rates = TransportRates()

    # Colectivo: 2 tramos largos (>9 km -> $600) * 2 personas = $2.400
    assert calc_trip_cost("Centro", stops, 2, "colectivo", rates, DEFAULT_ZONE_DISTANCES) == 2400

    # Uber (1 vehículo hasta 4 pax): 2 tramos * (1800 + 9.5 * 750) = 2 * 8925 = $17.850
    assert calc_trip_cost("Centro", stops, 2, "uber", rates, DEFAULT_ZONE_DISTANCES) == 17850

    # Mixto: ida colectivo ($1.200) + vuelta Uber ($8.925) = $10.125
    assert calc_trip_cost("Centro", stops, 2, "mixto", rates, DEFAULT_ZONE_DISTANCES) == 10125


def test_regression_generate_plans_snapshot(seed_places):
    """
    Test de regresión del motor completo:
    Presupuesto $25.000 (operable $22.500), 2 personas, desde Centro en colectivo.
    """
    result = generate_plans(
        places=seed_places,
        total_budget=25000,
        people=2,
        origin="Centro",
        mode="colectivo",
        selected_categories=["plaza", "museo", "comida"],
        distance_matrix=DEFAULT_ZONE_DISTANCES,
    )

    assert result["status"] == "ok"
    usable = result["budget_info"]["usable_budget"]
    assert usable == 22500

    plans = result["plans"]
    assert len(plans) >= 2

    # Verifica que estén ordenados por total_score descendente y dentro del presupuesto operable
    scores = [p["score"]["total_score"] for p in plans]
    assert scores == sorted(scores, reverse=True)

    for plan in plans:
        assert plan["total_cost"] <= usable
        assert plan["total_cost"] == plan["activities_cost"] + plan["transport_cost"]
        assert len(plan["stops"]) >= 1


def test_edge_cases_insufficient_budget_and_no_categories(seed_places):
    """Casos borde: presupuesto insuficiente y sin categorías seleccionadas."""
    low_budget = generate_plans(
        places=seed_places,
        total_budget=1000,
        people=4,
        origin="Centro",
        mode="uber",
        selected_categories=["comida"],
        distance_matrix=DEFAULT_ZONE_DISTANCES,
    )
    assert low_budget["status"] == "insufficient_budget"
    assert low_budget["plans"] == []
    assert low_budget["min_total_budget_recommended"] > 1000

    no_cats = generate_plans(
        places=seed_places,
        total_budget=30000,
        people=2,
        origin="Centro",
        mode="colectivo",
        selected_categories=[],
        distance_matrix=DEFAULT_ZONE_DISTANCES,
    )
    assert no_cats["status"] == "no_categories"
    assert no_cats["plans"] == []
    