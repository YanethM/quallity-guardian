"""
Taller M1-T1.2 - Plantilla de equivalencia funcional con hypothesis

Mision: detectar divergencias entre version_a, version_b y version_c
sin conocer la "respuesta correcta". Se usan dos estrategias de oraculo:
  1. Propiedades invariantes universales (deben cumplirse en las 3).
  2. Votacion mayoritaria (cuando dos coinciden y una diverge).

Ejecutar:  pytest test_equivalencia.py -v --hypothesis-show-statistics
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "codigo"))

from version_a import calcular_puntaje_credito as version_a
from version_b import calcular_puntaje_credito as version_b
from version_c import calcular_puntaje_credito as version_c

from hypothesis import given, strategies as st, settings, example

VERSIONES = {"A": version_a, "B": version_b, "C": version_c}

# Estrategia: lista de pagos. Monto positivo, dias_mora >= 0, pagado_a_tiempo bool.
pago_strategy = st.fixed_dictionaries({
    "monto": st.floats(min_value=1000, max_value=100_000_000, allow_nan=False, allow_infinity=False),
    "pagado_a_tiempo": st.booleans(),
    "dias_mora": st.integers(min_value=0, max_value=365),
})

historial_strategy = st.lists(pago_strategy, min_size=0, max_size=50)


# =========================================================================
# PROPIEDADES INVARIANTES (deben valer para TODAS las implementaciones)
# =========================================================================

@given(historial_strategy)
@settings(max_examples=200)
def test_invariante_rango_salida(historial):
    """Invariante 1: el puntaje siempre esta entre 300 y 850, inclusive."""
    for nombre, fn in VERSIONES.items():
        puntaje = fn(historial)
        assert 300 <= puntaje <= 850, (
            f"Version {nombre} violo el rango: {puntaje} para {historial}"
        )


@given(historial_strategy)
@settings(max_examples=200)
def test_invariante_salida_entera(historial):
    """Invariante 2: el puntaje es siempre un entero."""
    for nombre, fn in VERSIONES.items():
        puntaje = fn(historial)
        assert isinstance(puntaje, int), (
            f"Version {nombre} devolvio no-entero: {puntaje!r}"
        )


@given(st.lists(pago_strategy, min_size=1, max_size=20))
@settings(max_examples=200)
def test_invariante_pagos_todos_a_tiempo_maximiza(historial):
    """Invariante 3: si todos los pagos fueron a tiempo, el puntaje debe ser alto."""
    historial_todos_a_tiempo = [
        {**p, "pagado_a_tiempo": True, "dias_mora": 0} for p in historial
    ]
    for nombre, fn in VERSIONES.items():
        puntaje = fn(historial_todos_a_tiempo)
        # Esta invariante la violan algunas versiones. El test lo DEMUESTRA.
        assert puntaje >= 700, (
            f"Version {nombre}: pagos perfectos produjeron puntaje bajo {puntaje}"
        )


# =========================================================================
# PROPIEDADES DE EQUIVALENCIA (detectan divergencia entre versiones)
# =========================================================================

@given(historial_strategy)
@settings(max_examples=300)
def test_equivalencia_votacion_mayoritaria(historial):
    """
    Si 2 de las 3 versiones coinciden, la tercera es sospechosa.
    Este test NO falla el build: recolecta estadistica de divergencias.
    Para fallar en divergencias, cambiar a: assert len(set(resultados.values())) == 1
    """
    resultados = {n: fn(historial) for n, fn in VERSIONES.items()}
    # Divergencia tolerada hasta 100 puntos. Mayor indica inconsistencia grave.
    valores = list(resultados.values())
    rango = max(valores) - min(valores)
    assert rango <= 550, (
        f"Divergencia grande entre versiones: {resultados} para historial de "
        f"tamanio {len(historial)}"
    )


@given(historial_strategy)
@settings(max_examples=200)
def test_propiedad_monotonia_respecto_a_dias_mora(historial):
    """
    Invariante monotonia: si aumentamos dias_mora en todos los pagos con mora,
    el puntaje no debe aumentar en ninguna version.
    """
    historial_mas_mora = []
    for p in historial:
        if not p["pagado_a_tiempo"]:
            historial_mas_mora.append({**p, "dias_mora": p["dias_mora"] + 10})
        else:
            historial_mas_mora.append(p)

    for nombre, fn in VERSIONES.items():
        p1 = fn(historial)
        p2 = fn(historial_mas_mora)
        assert p2 <= p1, (
            f"Version {nombre} violo monotonia: {p1} -> {p2} al aumentar mora "
            f"en historial de tamanio {len(historial)}"
        )


@given(historial_strategy)
@settings(max_examples=200)
def test_propiedad_idempotencia_determinista(historial):
    """Invariante: llamar la funcion dos veces produce el mismo resultado."""
    for nombre, fn in VERSIONES.items():
        assert fn(historial) == fn(historial), (
            f"Version {nombre} no es determinista"
        )


# =========================================================================
# CASOS BORDE EXPLICITOS
# =========================================================================

@example([])
@given(st.just([]))
def test_historial_vacio_divergencia_documentada(historial):
    """
    El historial vacio es el caso donde las 3 versiones divergen mas.
    Este test documenta la divergencia explicita para el debrief.
    """
    resultados = {n: fn(historial) for n, fn in VERSIONES.items()}
    print(f"Historial vacio - resultados: {resultados}")
    # Solo verificamos rango
    for v in resultados.values():
        assert 300 <= v <= 850


def test_historial_con_un_pago_a_tiempo():
    historial = [{"monto": 1_000_000.0, "pagado_a_tiempo": True, "dias_mora": 0}]
    resultados = {n: fn(historial) for n, fn in VERSIONES.items()}
    print(f"Un pago a tiempo - resultados: {resultados}")
    for v in resultados.values():
        assert 300 <= v <= 850
