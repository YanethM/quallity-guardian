"""
Procesador de Reclamos de Seguro Vehicular - VERSION CORREGIDA
Solucionario docente. NO entregar al estudiante antes de la fase 4.

Correcciones respecto a procesador_reclamos.py:
  Bug 1: max -> min en R5
  Bug 2: formula invertida -> monto_base = monto_danio - (monto_danio * dedu)
  Bug 3: >= -> > en R3
  Bug 4: > -> >= en R6
  Bug 5: validacion explicita de tipos validos
"""

from datetime import datetime
from typing import Dict, Any

TIPOS_VALIDOS = {"colision", "robo", "danios_naturales", "vidrios"}
ESTADOS_NO_VIGENTES = {"vencida", "suspendida"}
FACTOR_DEPRECIACION = 0.85
UMBRAL_ANTIGUEDAD_ANIOS = 5
DIAS_MAX_REPORTE = 30


def _parsear_fecha(valor: str) -> datetime:
    return datetime.fromisoformat(valor)


def procesar_reclamo_seguro(reclamo: Dict[str, Any], poliza: Dict[str, Any]) -> Dict[str, Any]:
    if reclamo["monto_danio"] < 0:
        raise ValueError("monto_danio no puede ser negativo")
    if poliza["deducible_pct"] < 0 or poliza["deducible_pct"] > 1:
        raise ValueError("deducible_pct fuera de rango [0,1]")
    # FIX Bug 5: validacion explicita de tipo
    if reclamo["tipo"] not in TIPOS_VALIDOS:
        raise ValueError(f"tipo invalido: {reclamo['tipo']}")

    resultado = {
        "reclamo_id": reclamo["id"],
        "aprobado": False,
        "monto_pagar": 0.0,
        "motivo": "",
        "aplico_deducible": False,
        "aplico_depreciacion": False,
    }

    if poliza["estado"] in ESTADOS_NO_VIGENTES:
        resultado["motivo"] = "POLIZA_NO_VIGENTE"
        return resultado

    fecha_siniestro = _parsear_fecha(reclamo["fecha_siniestro"])
    fecha_inicio = _parsear_fecha(poliza["fecha_inicio"])
    fecha_fin = _parsear_fecha(poliza["fecha_fin"])

    if fecha_siniestro < fecha_inicio or fecha_siniestro > fecha_fin:
        resultado["motivo"] = "SINIESTRO_FUERA_DE_VIGENCIA"
        return resultado

    fecha_reporte = _parsear_fecha(reclamo["fecha_reporte"])
    dias_desde_siniestro = (fecha_reporte - fecha_siniestro).days

    # FIX Bug 3: > en vez de >=
    if dias_desde_siniestro > DIAS_MAX_REPORTE:
        resultado["motivo"] = "REPORTE_TARDIO"
        return resultado

    tipo = reclamo["tipo"]
    if tipo == "vidrios":
        deducible_aplicable = 0.0
        aplico_deducible = False
    else:
        deducible_aplicable = poliza["deducible_pct"]
        aplico_deducible = True

    # FIX Bug 2: formula correcta de deducible
    monto_base = reclamo["monto_danio"] - (reclamo["monto_danio"] * deducible_aplicable)

    aplico_depreciacion = False
    # FIX Bug 4: >= en vez de >
    if tipo in ("robo", "danios_naturales") and poliza["antiguedad_vehiculo_anios"] >= UMBRAL_ANTIGUEDAD_ANIOS:
        monto_depreciado = monto_base * FACTOR_DEPRECIACION
        aplico_depreciacion = True
    else:
        monto_depreciado = monto_base

    # FIX Bug 1: min en vez de max
    monto_pagar = min(monto_depreciado, poliza["suma_asegurada"])

    resultado["aprobado"] = True
    resultado["monto_pagar"] = monto_pagar
    resultado["motivo"] = "OK"
    resultado["aplico_deducible"] = aplico_deducible
    resultado["aplico_depreciacion"] = aplico_depreciacion
    return resultado
