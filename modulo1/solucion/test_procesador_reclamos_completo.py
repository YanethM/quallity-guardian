"""
Suite de referencia del docente - Taller M1-T1.1
20 pruebas que cubren las 7 reglas de la especificacion.

Cuando se ejecuta contra procesador_reclamos.py (con bugs):
    esperado: fallan entre 8 y 12 tests
Cuando se ejecuta contra procesador_reclamos_fix.py:
    esperado: los 20 tests pasan

Uso:
    pytest test_procesador_reclamos_completo.py -v
"""

import sys
import os
from pathlib import Path

# Permite ejecutar la suite apuntando al codigo buggy o al fix
# segun la variable de entorno PROCESADOR_MODE.
MODE = os.getenv("PROCESADOR_MODE", "buggy")
root = Path(__file__).resolve().parent.parent
if MODE == "fix":
    sys.path.insert(0, str(root / "solucion"))
    from procesador_reclamos_fix import procesar_reclamo_seguro
else:
    sys.path.insert(0, str(root / "codigo"))
    from procesador_reclamos import procesar_reclamo_seguro

import pytest


@pytest.fixture
def reclamo_base():
    return {
        "id": "r-001",
        "monto_danio": 20_000_000.0,
        "fecha_siniestro": "2026-03-10",
        "fecha_reporte": "2026-03-20",
        "tipo": "colision",
    }


@pytest.fixture
def poliza_base():
    return {
        "numero": "POL-99",
        "estado": "vigente",
        "fecha_inicio": "2025-06-01",
        "fecha_fin": "2026-05-31",
        "deducible_pct": 0.10,
        "suma_asegurada": 50_000_000.0,
        "antiguedad_vehiculo_anios": 3,
    }


# --- R7: caso feliz -------------------------------------------------------

def test_R7_caso_feliz_colision_paga_monto_menos_deducible(reclamo_base, poliza_base):
    r = procesar_reclamo_seguro(reclamo_base, poliza_base)
    assert r["aprobado"] is True
    assert r["monto_pagar"] == 18_000_000.0  # 20M - 2M de deducible
    assert r["motivo"] == "OK"


# --- R1: estado de la poliza ---------------------------------------------

def test_R1_poliza_vencida_se_rechaza(reclamo_base, poliza_base):
    poliza_base["estado"] = "vencida"
    r = procesar_reclamo_seguro(reclamo_base, poliza_base)
    assert r["aprobado"] is False
    assert r["motivo"] == "POLIZA_NO_VIGENTE"
    assert r["monto_pagar"] == 0


def test_R1_poliza_suspendida_se_rechaza(reclamo_base, poliza_base):
    poliza_base["estado"] = "suspendida"
    r = procesar_reclamo_seguro(reclamo_base, poliza_base)
    assert r["motivo"] == "POLIZA_NO_VIGENTE"


# --- R2: vigencia temporal -----------------------------------------------

def test_R2_siniestro_antes_del_inicio_se_rechaza(reclamo_base, poliza_base):
    reclamo_base["fecha_siniestro"] = "2025-05-31"
    reclamo_base["fecha_reporte"] = "2025-06-01"
    r = procesar_reclamo_seguro(reclamo_base, poliza_base)
    assert r["motivo"] == "SINIESTRO_FUERA_DE_VIGENCIA"


def test_R2_siniestro_en_fecha_inicio_exacta_se_aprueba(reclamo_base, poliza_base):
    reclamo_base["fecha_siniestro"] = "2025-06-01"
    reclamo_base["fecha_reporte"] = "2025-06-05"
    r = procesar_reclamo_seguro(reclamo_base, poliza_base)
    assert r["aprobado"] is True


def test_R2_siniestro_despues_del_fin_se_rechaza(reclamo_base, poliza_base):
    reclamo_base["fecha_siniestro"] = "2026-06-01"
    reclamo_base["fecha_reporte"] = "2026-06-02"
    r = procesar_reclamo_seguro(reclamo_base, poliza_base)
    assert r["motivo"] == "SINIESTRO_FUERA_DE_VIGENCIA"


# --- R3: ventana de reporte (detecta Bug 3) ------------------------------

def test_R3_reporte_a_los_30_dias_se_aprueba(reclamo_base, poliza_base):
    """Boundary: 30 dias exactos se consideran dentro de la ventana."""
    reclamo_base["fecha_siniestro"] = "2026-03-10"
    reclamo_base["fecha_reporte"] = "2026-04-09"  # 30 dias despues
    r = procesar_reclamo_seguro(reclamo_base, poliza_base)
    assert r["aprobado"] is True, "30 dias es el limite inclusivo"


def test_R3_reporte_a_los_31_dias_se_rechaza(reclamo_base, poliza_base):
    reclamo_base["fecha_siniestro"] = "2026-03-10"
    reclamo_base["fecha_reporte"] = "2026-04-10"  # 31 dias despues
    r = procesar_reclamo_seguro(reclamo_base, poliza_base)
    assert r["motivo"] == "REPORTE_TARDIO"


# --- R4: deducible (detecta Bug 2) ---------------------------------------

def test_R4_colision_aplica_deducible_completo(reclamo_base, poliza_base):
    reclamo_base["monto_danio"] = 10_000_000.0
    poliza_base["deducible_pct"] = 0.10
    r = procesar_reclamo_seguro(reclamo_base, poliza_base)
    assert r["monto_pagar"] == 9_000_000.0
    assert r["aplico_deducible"] is True


def test_R4_vidrios_no_aplica_deducible(reclamo_base, poliza_base):
    reclamo_base["tipo"] = "vidrios"
    reclamo_base["monto_danio"] = 1_000_000.0
    r = procesar_reclamo_seguro(reclamo_base, poliza_base)
    assert r["monto_pagar"] == 1_000_000.0
    assert r["aplico_deducible"] is False


# --- R5: tope por suma asegurada (detecta Bug 1) -------------------------

def test_R5_tope_por_suma_asegurada(reclamo_base, poliza_base):
    reclamo_base["monto_danio"] = 200_000_000.0
    poliza_base["suma_asegurada"] = 50_000_000.0
    r = procesar_reclamo_seguro(reclamo_base, poliza_base)
    assert r["monto_pagar"] == 50_000_000.0, (
        "El pago nunca puede superar la suma asegurada"
    )


def test_R5_monto_pequeno_no_topa_con_suma_asegurada(reclamo_base, poliza_base):
    reclamo_base["monto_danio"] = 1_000_000.0
    poliza_base["suma_asegurada"] = 50_000_000.0
    r = procesar_reclamo_seguro(reclamo_base, poliza_base)
    # deducible 10 por ciento sobre 1M = 100k, paga 900k
    assert r["monto_pagar"] == 900_000.0


# --- R6: depreciacion (detecta Bug 4) ------------------------------------

def test_R6_robo_con_5_anios_exactos_aplica_depreciacion(reclamo_base, poliza_base):
    reclamo_base["tipo"] = "robo"
    reclamo_base["monto_danio"] = 10_000_000.0
    poliza_base["antiguedad_vehiculo_anios"] = 5
    poliza_base["deducible_pct"] = 0.10
    r = procesar_reclamo_seguro(reclamo_base, poliza_base)
    # 10M - 1M dedu = 9M * 0.85 = 7.65M
    assert r["monto_pagar"] == 7_650_000.0
    assert r["aplico_depreciacion"] is True


def test_R6_robo_con_4_anios_no_aplica_depreciacion(reclamo_base, poliza_base):
    reclamo_base["tipo"] = "robo"
    reclamo_base["monto_danio"] = 10_000_000.0
    poliza_base["antiguedad_vehiculo_anios"] = 4
    r = procesar_reclamo_seguro(reclamo_base, poliza_base)
    assert r["aplico_depreciacion"] is False
    assert r["monto_pagar"] == 9_000_000.0


def test_R6_colision_vieja_no_aplica_depreciacion(reclamo_base, poliza_base):
    reclamo_base["tipo"] = "colision"
    poliza_base["antiguedad_vehiculo_anios"] = 10
    r = procesar_reclamo_seguro(reclamo_base, poliza_base)
    assert r["aplico_depreciacion"] is False


# --- Excepciones y validaciones (detecta Bug 5) --------------------------

def test_excepcion_monto_negativo(reclamo_base, poliza_base):
    reclamo_base["monto_danio"] = -1
    with pytest.raises(ValueError):
        procesar_reclamo_seguro(reclamo_base, poliza_base)


def test_excepcion_deducible_fuera_de_rango_superior(reclamo_base, poliza_base):
    poliza_base["deducible_pct"] = 1.5
    with pytest.raises(ValueError):
        procesar_reclamo_seguro(reclamo_base, poliza_base)


def test_excepcion_deducible_negativo(reclamo_base, poliza_base):
    poliza_base["deducible_pct"] = -0.1
    with pytest.raises(ValueError):
        procesar_reclamo_seguro(reclamo_base, poliza_base)


def test_tipo_invalido_se_rechaza(reclamo_base, poliza_base):
    """La especificacion enumera 4 tipos validos. Un tipo desconocido debe rechazarse."""
    reclamo_base["tipo"] = "explosion"
    with pytest.raises(ValueError):
        procesar_reclamo_seguro(reclamo_base, poliza_base)


def test_fecha_malformada_eleva_error(reclamo_base, poliza_base):
    reclamo_base["fecha_siniestro"] = "no-es-fecha"
    with pytest.raises(ValueError):
        procesar_reclamo_seguro(reclamo_base, poliza_base)
