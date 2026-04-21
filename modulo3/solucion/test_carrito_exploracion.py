"""
Suite de referencia del docente - detecta los 6 bugs del carrito
que la suite automatica omite.

Cuando se ejecuta contra carrito.py original: fallan los 6 tests.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "ecommerce"))

import pytest
from carrito import CarritoCompra, Producto


@pytest.fixture
def producto_libro():
    return Producto(sku="LIB-001", nombre="Libro", precio=100_000.0, stock=10)


@pytest.fixture
def carrito():
    return CarritoCompra(usuario_id="u-001")


def test_bug1_actualizar_cantidad_rechaza_negativos(carrito, producto_libro):
    """Bug 1: actualizar_cantidad deberia rechazar cantidades negativas."""
    carrito.agregar(producto_libro, cantidad=2)
    with pytest.raises(ValueError):
        carrito.actualizar_cantidad("LIB-001", -5)


def test_bug2_carrito_expira_despues_de_ttl(carrito, producto_libro, monkeypatch):
    """Bug 2: el TTL nunca se impone. agregar deberia fallar si el carrito expiro."""
    carrito.creado_en = 0  # carrito del epoch
    assert not carrito.esta_vigente()
    with pytest.raises(RuntimeError):
        carrito.agregar(producto_libro, cantidad=1)


def test_bug3_confirmar_no_permite_stock_negativo(carrito, producto_libro):
    """Bug 3: confirmar deberia re-validar stock y no dejarlo negativo."""
    carrito.agregar(producto_libro, cantidad=2)
    producto_libro.stock = 0  # stock agotado entre agregar y confirmar
    with pytest.raises(ValueError):
        carrito.confirmar({"LIB-001": producto_libro})
    assert producto_libro.stock >= 0


def test_bug4_no_permite_operaciones_despues_de_confirmar(carrito, producto_libro):
    """Bug 4: un carrito confirmado no debe aceptar mas operaciones."""
    carrito.agregar(producto_libro, cantidad=1)
    carrito.confirmar({"LIB-001": producto_libro})
    with pytest.raises(RuntimeError):
        carrito.agregar(producto_libro, cantidad=1)
    with pytest.raises(RuntimeError):
        carrito.aplicar_cupon("BIENVENIDA10")


def test_bug5_cupon_se_limpia_al_vaciar_carrito(carrito, producto_libro):
    """Bug 5: el cupon debe descartarse cuando el carrito queda vacio."""
    carrito.agregar(producto_libro, cantidad=1)
    carrito.aplicar_cupon("BIENVENIDA10")
    carrito.eliminar("LIB-001")
    assert carrito.cupon_aplicado is None


def test_bug6_iva_se_calcula_sobre_subtotal_con_descuento_aplicado(carrito, producto_libro):
    """Bug 6: el IVA en Colombia se calcula sobre base imponible tras descuento."""
    carrito.agregar(producto_libro, cantidad=1)  # subtotal 100_000
    carrito.aplicar_cupon("BIENVENIDA10")        # descuento 10%
    # Base: 100000 - 10000 = 90000; IVA: 90000 * 0.19 = 17100
    assert carrito.impuestos() == pytest.approx(17_100.0)
    assert carrito.total() == pytest.approx(107_100.0)
