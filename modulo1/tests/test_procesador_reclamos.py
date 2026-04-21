"""
Taller M1-T1.1 - Plantilla de pruebas

Instrucciones:
1. NO MODIFIQUES procesador_reclamos.py hasta la fase 3.
2. Cada prueba debe validar una regla de la especificacion (R1..R7) o un
   caso especial (seccion 6). Nombra cada prueba con el formato:
        test_R3_reporte_tardio_rechaza_a_los_31_dias
3. Usa fixtures para los diccionarios base de reclamo y poliza.
4. Al final, ejecuta:  pytest -v
   y cuenta cuantos fallos obtienes. Cada fallo legitimo es un bug detectado.

Objetivo: llegar al menos a 8 pruebas (cubriendo las 7 reglas) y que los
fallos te permitan redactar al menos 5 bugs reales distintos.
"""

import pytest
from procesador_reclamos import procesar_reclamo_seguro


# --------------------------------------------------------------------------
# Fixtures base: representan un caso "feliz" valido por defecto.
# Cada prueba muta solo lo que necesita variar.
# --------------------------------------------------------------------------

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


# --------------------------------------------------------------------------
# TODO ESTUDIANTE: implementa las pruebas siguientes y agrega las que
# consideres necesarias. La lista es la minima. Un equipo sobresaliente
# agrega pruebas de equivalencia y limite (boundary value analysis).
# --------------------------------------------------------------------------


def test_R7_caso_feliz_colision_sin_depreciacion(reclamo_base, poliza_base):
    """Caso de la especificacion seccion 7: debe pagar 18_000_000."""
    # TODO
    raise NotImplementedError


def test_R1_poliza_vencida_se_rechaza(reclamo_base, poliza_base):
    # TODO
    raise NotImplementedError


def test_R1_poliza_suspendida_se_rechaza(reclamo_base, poliza_base):
    # TODO
    raise NotImplementedError


def test_R2_siniestro_antes_del_inicio_se_rechaza(reclamo_base, poliza_base):
    # TODO
    raise NotImplementedError


def test_R2_siniestro_en_fecha_inicio_exacta_se_aprueba(reclamo_base, poliza_base):
    """Boundary: la fecha_inicio es inclusiva."""
    # TODO
    raise NotImplementedError


def test_R2_siniestro_en_fecha_fin_exacta_se_aprueba(reclamo_base, poliza_base):
    """Boundary: la fecha_fin es inclusiva."""
    # TODO
    raise NotImplementedError


def test_R3_reporte_a_los_30_dias_se_aprueba(reclamo_base, poliza_base):
    """Boundary: 30 dias es el maximo permitido (inclusive)."""
    # TODO
    raise NotImplementedError


def test_R3_reporte_a_los_31_dias_se_rechaza(reclamo_base, poliza_base):
    # TODO
    raise NotImplementedError


def test_R4_vidrios_no_aplica_deducible(reclamo_base, poliza_base):
    """Un reclamo de vidrios de 1_000_000 debe pagar 1_000_000."""
    # TODO
    raise NotImplementedError


def test_R4_colision_aplica_deducible_completo(reclamo_base, poliza_base):
    """Un reclamo de colision de 10M con deducible 10 por ciento paga 9M."""
    # TODO
    raise NotImplementedError


def test_R5_tope_por_suma_asegurada(reclamo_base, poliza_base):
    """Si el monto calculado supera la suma asegurada, se paga la suma asegurada."""
    # TODO
    raise NotImplementedError


def test_R6_depreciacion_aplica_a_robo_con_5_anios_exactos(reclamo_base, poliza_base):
    """Boundary: antiguedad >= 5 aplica depreciacion."""
    # TODO
    raise NotImplementedError


def test_R6_depreciacion_no_aplica_a_colision_vieja(reclamo_base, poliza_base):
    """Aunque el vehiculo sea viejo, colision no deprecia."""
    # TODO
    raise NotImplementedError


def test_excepcion_monto_negativo(reclamo_base, poliza_base):
    # TODO
    raise NotImplementedError


def test_excepcion_deducible_fuera_de_rango(reclamo_base, poliza_base):
    # TODO
    raise NotImplementedError


def test_tipo_invalido_se_rechaza(reclamo_base, poliza_base):
    """La especificacion enumera 4 tipos validos. Un tipo desconocido debe rechazarse."""
    # TODO - esta prueba es pista hacia uno de los bugs
    raise NotImplementedError
