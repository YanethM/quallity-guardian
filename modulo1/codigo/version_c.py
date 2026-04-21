"""
Version C - generada por el prompt con reglas explicitas.
La unica que sigue las reglas punto a punto.
"""
from typing import List, Dict


def calcular_puntaje_credito(historial: List[Dict]) -> int:
    if not historial:
        return 600

    if all(p["pagado_a_tiempo"] for p in historial):
        return 850

    puntaje = 850
    for pago in historial:
        if not pago["pagado_a_tiempo"]:
            puntaje -= (pago["dias_mora"] * 5) + 20

    return max(300, min(850, puntaje))
