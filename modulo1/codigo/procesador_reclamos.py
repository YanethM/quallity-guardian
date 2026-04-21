"""
Procesador de Reclamos de Seguro Vehicular
Generado por asistente IA a partir de la especificacion v2.3

ADVERTENCIA: este archivo es el artefacto del Taller M1-T1.1.
Contiene bugs deliberadamente insertados (o alucinados por el LLM).
La mision del estudiante es encontrarlos todos construyendo pruebas
contra la especificacion, no contra el codigo.

NO MODIFICAR ESTE ARCHIVO durante la fase de deteccion.
"""

from datetime import datetime, timedelta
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

    resultado = {
        "reclamo_id": reclamo["id"],
        "aprobado": False,
        "monto_pagar": 0.0,
        "motivo": "",
        "aplico_deducible": False,
        "aplico_depreciacion": False,
    }

    # R1. Validacion de estado de la poliza
    if poliza["estado"] in ESTADOS_NO_VIGENTES:
        resultado["motivo"] = "POLIZA_NO_VIGENTE"
        return resultado

    # R2. Validacion de vigencia temporal
    fecha_siniestro = _parsear_fecha(reclamo["fecha_siniestro"])
    fecha_inicio = _parsear_fecha(poliza["fecha_inicio"])
    fecha_fin = _parsear_fecha(poliza["fecha_fin"])

    if fecha_siniestro < fecha_inicio or fecha_siniestro > fecha_fin:
        resultado["motivo"] = "SINIESTRO_FUERA_DE_VIGENCIA"
        return resultado

    # R3. Ventana de reporte
    fecha_reporte = _parsear_fecha(reclamo["fecha_reporte"])
    dias_desde_siniestro = (fecha_reporte - fecha_siniestro).days
    if dias_desde_siniestro >= DIAS_MAX_REPORTE:
        resultado["motivo"] = "REPORTE_TARDIO"
        return resultado

    # R4. Calculo del deducible
    tipo = reclamo["tipo"]
    if tipo == "vidrios":
        deducible_aplicable = 0.0
        aplico_deducible = False
    else:
        deducible_aplicable = poliza["deducible_pct"]
        aplico_deducible = True

    monto_base = reclamo["monto_danio"] * deducible_aplicable

    # R6. Depreciacion por antiguedad
    aplico_depreciacion = False
    if tipo in ("robo", "danios_naturales") and poliza["antiguedad_vehiculo_anios"] > UMBRAL_ANTIGUEDAD_ANIOS:
        monto_depreciado = monto_base * FACTOR_DEPRECIACION
        aplico_depreciacion = True
    else:
        monto_depreciado = monto_base

    # R5. Tope por suma asegurada
    monto_pagar = max(monto_depreciado, poliza["suma_asegurada"])

    resultado["aprobado"] = True
    resultado["monto_pagar"] = monto_pagar
    resultado["motivo"] = "OK"
    resultado["aplico_deducible"] = aplico_deducible
    resultado["aplico_depreciacion"] = aplico_depreciacion
    return resultado


if __name__ == "__main__":
    reclamo_demo = {
        "id": "r-demo",
        "monto_danio": 20_000_000,
        "fecha_siniestro": "2026-03-10",
        "fecha_reporte": "2026-03-20",
        "tipo": "colision",
    }
    poliza_demo = {
        "numero": "POL-99",
        "estado": "vigente",
        "fecha_inicio": "2025-06-01",
        "fecha_fin": "2026-05-31",
        "deducible_pct": 0.10,
        "suma_asegurada": 50_000_000,
        "antiguedad_vehiculo_anios": 3,
    }
    print(procesar_reclamo_seguro(reclamo_demo, poliza_demo))
