from math import ceil
from typing import Any, Dict, List, Optional, Sequence, Tuple
from src.config import PlannerDefaults, TransportRates

DEFAULT_ZONE_DISTANCES: Dict[Tuple[str, str], float] = {
    ("Centro", "Centro"): 1.5,
    ("Centro", "Paso del Rey"): 3.5,
    ("Centro", "La Reja / Los Robles"): 9.5,
    ("Centro", "Francisco Álvarez"): 8.0,
    ("Centro", "Trujui"): 7.5,
    ("Paso del Rey", "Paso del Rey"): 1.5,
    ("Paso del Rey", "La Reja / Los Robles"): 12.0,
    ("Paso del Rey", "Francisco Álvarez"): 11.0,
    ("Paso del Rey", "Trujui"): 9.0,
    ("La Reja / Los Robles", "La Reja / Los Robles"): 2.0,
    ("La Reja / Los Robles", "Francisco Álvarez"): 5.5,
    ("La Reja / Los Robles", "Trujui"): 14.0,
    ("Francisco Álvarez", "Francisco Álvarez"): 2.0,
    ("Francisco Álvarez", "Trujui"): 12.5,
    ("Trujui", "Trujui"): 2.0,
}


def compute_budget_breakdown(
    total_budget: float,
    contingency_rate: float = PlannerDefaults.contingency_rate,
) -> Dict[str, int]:
    """Desglosa el presupuesto total en margen de imprevistos (10%) y monto operable (90%)."""
    if total_budget < 0:
        raise ValueError("El presupuesto total no puede ser negativo.")
    if not (0 <= contingency_rate < 1):
        raise ValueError("La tasa de contingencia debe estar entre 0 y 1.")

    reserve_amount = round(total_budget * contingency_rate)
    usable_budget = round(total_budget - reserve_amount)
    return {
        "total_budget": round(total_budget),
        "contingency_rate": contingency_rate,
        "contingency_reserve": reserve_amount,
        "usable_budget": usable_budget,
    }


def get_distance_km(
    origin: str,
    destination: str,
    distance_matrix: Optional[Dict[Tuple[str, str], float]] = None,
) -> float:
    matrix = distance_matrix or DEFAULT_ZONE_DISTANCES
    if (origin, destination) in matrix:
        return float(matrix[(origin, destination)])
    if (destination, origin) in matrix:
        return float(matrix[(destination, origin)])
    return PlannerDefaults.default_distance_km


def get_bus_fare_by_km(km: float, rates: TransportRates = TransportRates()) -> int:
    if km <= 4.0:
        return rates.bus_short
    if km <= 9.0:
        return rates.bus_med
    return rates.bus_long


def get_uber_leg_cost(
    km: float,
    people: int,
    rates: TransportRates = TransportRates(),
) -> float:
    if people < 1:
        raise ValueError("La cantidad de personas debe ser al menos 1.")
    cars_needed = max(1, ceil(people / rates.uber_max_pax))
    return (rates.uber_base + km * rates.uber_km) * cars_needed


def calc_trip_cost(
    origin: str,
    stops: Sequence[Dict[str, Any]],
    people: int,
    mode: str,
    rates: TransportRates = TransportRates(),
    distance_matrix: Optional[Dict[Tuple[str, str], float]] = None,
) -> int:
    """Calcula el costo total de ida, tramos intermedios y vuelta al origen."""
    if mode not in {"colectivo", "uber", "mixto"}:
        raise ValueError(f"Modo de transporte inválido: {mode}")
    if not stops:
        return 0

    legs: List[float] = []
    current_zone = origin
    for stop in stops:
        legs.append(get_distance_km(current_zone, stop["zone"], distance_matrix))
        current_zone = stop["zone"]
    legs.append(get_distance_km(current_zone, origin, distance_matrix))

    total_transport = 0.0
    for idx, km in enumerate(legs):
        is_return_leg = idx == len(legs) - 1
        if mode == "colectivo":
            total_transport += get_bus_fare_by_km(km, rates) * people
        elif mode == "uber":
            total_transport += get_uber_leg_cost(km, people, rates)
        elif mode == "mixto":
            if is_return_leg:
                total_transport += get_uber_leg_cost(km, people, rates)
            else:
                total_transport += get_bus_fare_by_km(km, rates) * people

    return round(total_transport)


def score_itinerary(
    stops: Sequence[Dict[str, Any]],
    total_cost: int,
    usable_budget: int,
    origin: str,
    distance_matrix: Optional[Dict[Tuple[str, str], float]] = None,
) -> Dict[str, float]:
    """
    Calcula un puntaje transparente (0 a 100) basado en 3 criterios:
    - Eficiencia presupuestaria (40 pts)
    - Cercanía promedio al punto de partida (30 pts)
    - Diversidad de categorías (30 pts)
    """
    if usable_budget <= 0 or total_cost > usable_budget or not stops:
        return {"total_score": 0.0, "budget_score": 0.0, "proximity_score": 0.0, "variety_score": 0.0}

    utilization = total_cost / usable_budget
    budget_score = round(40.0 * min(1.0, 0.35 + 0.65 * utilization), 2)

    avg_km = sum(get_distance_km(origin, s["zone"], distance_matrix) for s in stops) / len(stops)
    proximity_factor = max(0.0, 1.0 - (avg_km / 15.0))
    proximity_score = round(30.0 * proximity_factor, 2)

    unique_categories = len({s["category"] for s in stops})
    variety_score = round(30.0 * (unique_categories / 3.0), 2)

    total_score = round(budget_score + proximity_score + variety_score, 2)
    return {
        "total_score": total_score,
        "budget_score": budget_score,
        "proximity_score": proximity_score,
        "variety_score": variety_score,
    }


def evaluate_itinerary(
    plan_id: str,
    title: str,
    tag: str,
    stops: Sequence[Dict[str, Any]],
    origin: str,
    people: int,
    mode: str,
    total_budget: float,
    contingency_rate: float = PlannerDefaults.contingency_rate,
    rates: TransportRates = TransportRates(),
    distance_matrix: Optional[Dict[Tuple[str, str], float]] = None,
) -> Dict[str, Any]:
    budget_info = compute_budget_breakdown(total_budget, contingency_rate)
    usable_budget = budget_info["usable_budget"]

    activities_cost = sum(int(s["price_per_person"]) * people for s in stops)
    transport_cost = calc_trip_cost(origin, stops, people, mode, rates, distance_matrix)
    total_cost = activities_cost + transport_cost
    scoring = score_itinerary(stops, total_cost, usable_budget, origin, distance_matrix)

    return {
        "id": plan_id,
        "title": title,
        "tag": tag,
        "stops": list(stops),
        "activities_cost": activities_cost,
        "transport_cost": transport_cost,
        "total_cost": total_cost,
        "per_person": round(total_cost / people),
        "remaining_usable_budget": usable_budget - total_cost,
        "contingency_reserve": budget_info["contingency_reserve"],
        "total_unspent_with_reserve": budget_info["total_budget"] - total_cost,
        "fits_usable_budget": total_cost <= usable_budget,
        "score": scoring,
    }


def generate_plans(
    places: Sequence[Dict[str, Any]],
    total_budget: float,
    people: int,
    origin: str,
    mode: str,
    selected_categories: Sequence[str],
    contingency_rate: float = PlannerDefaults.contingency_rate,
    rates: TransportRates = TransportRates(),
    distance_matrix: Optional[Dict[Tuple[str, str], float]] = None,
) -> Dict[str, Any]:
    """Genera y rankea las opciones de itinerario válidas dentro del presupuesto operable."""
    budget_info = compute_budget_breakdown(total_budget, contingency_rate)
    usable_budget = budget_info["usable_budget"]

    if not selected_categories:
        return {
            "status": "no_categories",
            "message": "Seleccioná al menos una categoría.",
            "budget_info": budget_info,
            "plans": [],
        }

    available = [p for p in places if p["category"] in selected_categories]
    if not available:
        return {
            "status": "no_places",
            "message": "No hay lugares disponibles para las categorías elegidas.",
            "budget_info": budget_info,
            "plans": [],
        }

    by_prox_cost = sorted(
        available,
        key=lambda p: p["price_per_person"] + get_distance_km(origin, p["zone"], distance_matrix) * 100,
    )
    plazas = sorted([p for p in available if p["category"] == "plaza"], key=lambda p: p["price_per_person"])
    museos = sorted([p for p in available if p["category"] == "museo"], key=lambda p: p["price_per_person"])
    comidas = sorted([p for p in available if p["category"] == "comida"], key=lambda p: p["price_per_person"])

    candidates: List[Dict[str, Any]] = []

    # Opción 1: Máximo ahorro
    cheap_stops = by_prox_cost[:2]
    if cheap_stops:
        p1 = evaluate_itinerary(
            "plan-1", "Escapada Gasolera en Moreno", "Opción 1 · Máximo Ahorro",
            cheap_stops, origin, people, mode, total_budget, contingency_rate, rates, distance_matrix
        )
        if not p1["fits_usable_budget"] and len(cheap_stops) > 1:
            p1 = evaluate_itinerary(
                "plan-1", "Paseo Express Cercano", "Opción 1 · Máximo Ahorro",
                [cheap_stops[0]], origin, people, mode, total_budget, contingency_rate, rates, distance_matrix
            )
        candidates.append(p1)

    # Opción 2: Equilibrado (aire libre/cultura + gastronomía cercana)
    balanced_stops: List[Dict[str, Any]] = []
    first_pick = plazas[0] if plazas else (museos[0] if museos else None)
    if first_pick:
        balanced_stops.append(first_pick)

    if comidas:
        same_zone_food = next((c for c in comidas if first_pick and c["zone"] == first_pick["zone"]), comidas[0])
        if all(s["id"] != same_zone_food["id"] for s in balanced_stops):
            balanced_stops.append(same_zone_food)
    elif museos and (not first_pick or museos[0]["id"] != first_pick["id"]):
        balanced_stops.append(museos[0])

    if balanced_stops:
        candidates.append(
            evaluate_itinerary(
                "plan-2", "Paseo + Gastronomía Local", "Opción 2 · Equilibrado",
                balanced_stops, origin, people, mode, total_budget, contingency_rate, rates, distance_matrix
            )
        )

    # Opción 3: Circuito completo (naturaleza + museo + gastronomía)
    full_stops: List[Dict[str, Any]] = []
    iconic_nature = next((p for p in plazas if p["id"] == "dique-roggero"), plazas[0] if plazas else None)
    iconic_culture = next((m for m in museos if m["id"] == "museo-molina-campos"), museos[0] if museos else None)
    target_zone = iconic_nature["zone"] if iconic_nature else "Centro"
    iconic_food = next((c for c in comidas if c["zone"] == target_zone), comidas[-1] if comidas else None)

    for item in (iconic_nature, iconic_culture, iconic_food):
        if item and all(s["id"] != item["id"] for s in full_stops):
            full_stops.append(item)

    for p in available:
        if len(full_stops) >= 3:
            break
        if all(s["id"] != p["id"] for s in full_stops):
            full_stops.append(p)

    if full_stops:
        candidates.append(
            evaluate_itinerary(
                "plan-3", "Circuito Turístico Completo", "Opción 3 · Experiencia Full",
                full_stops, origin, people, mode, total_budget, contingency_rate, rates, distance_matrix
            )
        )

    valid_plans: List[Dict[str, Any]] = []
    seen_signatures = set()

    for plan in candidates:
        sig = "|".join(s["id"] for s in plan["stops"])
        if plan["fits_usable_budget"] and sig not in seen_signatures:
            seen_signatures.add(sig)
            valid_plans.append(plan)

    if not valid_plans:
        min_needed_usable = min(p["total_cost"] for p in candidates)
        min_total_recommended = ceil(min_needed_usable / (1 - contingency_rate))
        return {
            "status": "insufficient_budget",
            "message": f"Ningún itinerario entra en el presupuesto operable de ${usable_budget:,}.",
            "min_usable_required": min_needed_usable,
            "min_total_budget_recommended": min_total_recommended,
            "budget_info": budget_info,
            "plans": [],
        }

    # Ordenar por score de Ciencia de Datos de mayor a menor
    valid_plans.sort(key=lambda p: p["score"]["total_score"], reverse=True)

    return {
        "status": "ok",
        "message": f"Se encontraron {len(valid_plans)} opciones válidas.",
        "budget_info": budget_info,
        "plans": valid_plans,
    }
