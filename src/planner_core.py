# src/planner_core.py - Lógica pura del planificador
MARGEN = 0.10
TRANSPORTE_POR_KM = 150.5

def calcular_costo_total(costo_base, distancia_km):
    transporte = distancia_km * TRANSPORTE_POR_KM
    subtotal = costo_base + transporte
    return subtotal * (1 + MARGEN)

def calcular_scoring(lugar, presupuesto_usuario):
    # Scoring simple: si está dentro del presupuesto, puntaje alto
    if lugar['costo'] <= presupuesto_usuario:
        return 100
    return 50

def generar_plan(lugares, presupuesto, zona_inicio):
    plan = []
    total = 0
    for lugar in lugares:
        costo = calcular_costo_total(lugar['costo'], lugar['distancia'])
        if total + costo <= presupuesto:
            plan.append(lugar)
            total += costo
    return {"plan": plan, "costo_total": total, "zona": zona_inicio}
