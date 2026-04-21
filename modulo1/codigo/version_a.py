"""
Version A - generada por el prompt minimalista.
Implementa el puntaje con una heuristica simple.
"""
from typing import List, Dict


def calcular_puntaje_credito(historial: List[Dict]) -> int:
    if not historial:
        return 500

    total = len(historial)
    a_tiempo = sum(1 for p in historial if p["pagado_a_tiempo"])
    ratio = a_tiempo / total

    puntaje = 300 + int(550 * ratio)
    return max(300, min(850, puntaje))
