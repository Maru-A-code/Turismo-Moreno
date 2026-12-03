# Arquitectura - Turismo Moreno

## Objetivo
Crear una guía turística web para el partido de Moreno, accesible desde celular.

## Tecnologías
- Frontend: HTML, CSS, JavaScript
- Backend: Python (Flask)
- Testing: Pytest (test de regresión)
- Repositorio: GitHub

## Estructura de archivos
/Turismo-Moreno
├── index.html -> Página principal
├── lugares_turisticos.txt -> Base de datos inicial de lugares
├── test_regresion.py -> Test que evita que se rompa la web
├── arquitectura.md -> Este archivo
├── ia.md -> Uso de IA
└── style.css -> Estilos (a crear)

## Flujo
1. El usuario entra a index.html
2. Ve la lista de lugares (que viene de lugares_turisticos.txt)
3. Puede filtrar por zona: Moreno Centro, La Reja, Paso del Rey

## Roles del equipo
- Maru: Product Owner / QA
- Equipo: Desarrollo y contenido

## Próximos pasos
- [ ] Crear style.css
- [ ] Pasar lugares_turisticos.txt a formato JSON
- [ ] Hacer que los tests corran automático con GitHub Actions
