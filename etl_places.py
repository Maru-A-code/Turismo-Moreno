import json

def validar_lugar(lugar):
    return "nombre" in lugar and "costo" in lugar

def limpiar_y_cargar(ruta="data/raw/places_moreno_seed.json"):
    with open(ruta, "r", encoding="utf-8") as f:
        data = json.load(f)
    return [l for l in data if validar_lugar(l)]
