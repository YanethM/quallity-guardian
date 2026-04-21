"""
Suite "generada por IA" que pasa al 100%.

El problema: solo cubre happy path y casos obvios.
Los 7 bugs del carrito NO se detectan con estas pruebas.
"""

import pytest
from carrito import CarritoCompra, Producto


@pytest.fixture
def producto_libro():
    return Producto(sku="LIB-001", nombre="Libro de QA", precio=100_000.0, stock=10)


@pytest.fixture
def producto_curso():
    return Producto(sku="CUR-001", nombre="Curso online", precio=250_000.0, stock=5, es_digital=True)


@pytest.fixture
def carrito():
    return CarritoCompra(usuario_id="u-001")


def test_agregar_producto(carrito, producto_libro):
    carrito.agregar(producto_libro, cantidad=2)
    assert len(carrito.lineas) == 1
    assert carrito.lineas["LIB-001"].cantidad == 2


def test_calcular_subtotal(carrito, producto_libro):
    carrito.agregar(producto_libro, cantidad=2)
    assert carrito.subtotal() == 200_000.0


def test_calcular_iva(carrito, producto_libro):
    carrito.agregar(producto_libro, cantidad=1)
    assert carrito.impuestos() == 19_000.0


def test_calcular_total_sin_cupon(carrito, producto_libro):
    carrito.agregar(producto_libro, cantidad=1)
    assert carrito.total() == 119_000.0


def test_aplicar_cupon_bienvenida(carrito, producto_libro):
    carrito.agregar(producto_libro, cantidad=1)
    carrito.aplicar_cupon("BIENVENIDA10")
    assert carrito.descuento() == 10_000.0


def test_eliminar_producto(carrito, producto_libro):
    carrito.agregar(producto_libro)
    carrito.eliminar("LIB-001")
    assert "LIB-001" not in carrito.lineas


def test_confirmar_descuenta_stock(carrito, producto_libro):
    carrito.agregar(producto_libro, cantidad=3)
    inventario = {"LIB-001": producto_libro}
    resumen = carrito.confirmar(inventario)
    assert producto_libro.stock == 7
    assert resumen["total"] > 0


def test_stock_insuficiente_levanta_error(carrito, producto_libro):
    with pytest.raises(ValueError):
        carrito.agregar(producto_libro, cantidad=999)


def test_cupon_invalido_levanta_error(carrito):
    with pytest.raises(ValueError):
        carrito.aplicar_cupon("NO_EXISTE")


def test_actualizar_cantidad(carrito, producto_libro):
    carrito.agregar(producto_libro, cantidad=1)
    carrito.actualizar_cantidad("LIB-001", 5)
    assert carrito.lineas["LIB-001"].cantidad == 5
