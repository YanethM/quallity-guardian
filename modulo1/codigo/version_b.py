"""
Version B - generada por el prompt con ejemplo.
Penaliza mora ponderando por monto (aunque el prompt no lo pedia explicitamente).
"""
from typing import List, Dict


def calcular_puntaje_credito(historial: List[Dict]) -> int:
    if not historial:
        return 650

    puntaje_base = 850
    monto_total = sum(p["monto"] for p in historial) or 1

    for pago in historial:
        if not pago["pagado_a_tiempo"]:
            peso_monto = pago["monto"] / monto_total
            penalizacion = pago["dias_mora"] * 10 * peso_monto * 100
            puntaje_base -= penalizacion

    puntaje = int(puntaje_base)
    return max(300, min(850, puntaje))
