"""
e-Ship Returns Automation — Punto de entrada principal.

Uso:
    python main.py                      # Ejecuta demo con casos de prueba
    python main.py data/sample.json     # Ejecuta desde archivo JSON
"""

from app.interfaces.cli.runner import main

if __name__ == "__main__":
    main()
