"""
Carrito de compras - e-commerce Mini.

Codigo "generado por IA" a partir de una especificacion simple.
Los tests automaticos que vienen con el pasan al 100%.

Sin embargo, contiene 7 bugs deliberados:
  - 2 detectables con pruebas convencionales (los tests solo omiten el caso)
  - 5 detectables solo con exploracion activa

La mision del estudiante es encontrarlos aplicando heuristicas.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
import time


@dataclass
class Producto:
    sku: str
    nombre: str
    precio: float        # en COP
    stock: int
    es_digital: bool = False


@dataclass
class LineaCarrito:
    sku: str
    cantidad: int
    precio_unitario_al_agregar: float  # snapshot del precio al momento de agregar


class CarritoCompra:
    """
    Especificacion (version 1.0):
    - Un carrito pertenece a un usuario (o es anonimo).
    - Agregar, actualizar cantidad, eliminar item.
    - Calcular subtotal, impuestos (19%) y total.
    - Aplicar cupon de descuento con codigo.
    - Confirmar pedido: descuenta stock y vacia el carrito.
    - El carrito persiste por 24 horas (ttl).
    """

    IVA = 0.19
    TTL_SEGUNDOS = 24 * 3600
    CUPONES = {
        "BIENVENIDA10": 0.10,
        "NAVIDAD2026": 0.25,
        "AMIGO": 0.05,
    }

    def __init__(self, usuario_id: Optional[str] = None):
        self.usuario_id = usuario_id
        self.lineas: Dict[str, LineaCarrito] = {}
        self.cupon_aplicado: Optional[str] = None
        self.creado_en = time.time()
        self.confirmado = False

    def agregar(self, producto: Producto, cantidad: int = 1) -> None:
        if cantidad <= 0:
            raise ValueError("cantidad debe ser positiva")
        if producto.stock < cantidad:
            raise ValueError("stock insuficiente")

        if producto.sku in self.lineas:
            self.lineas[producto.sku].cantidad += cantidad
        else:
            self.lineas[producto.sku] = LineaCarrito(
                sku=producto.sku,
                cantidad=cantidad,
                precio_unitario_al_agregar=producto.precio,
            )

    def actualizar_cantidad(self, sku: str, nueva_cantidad: int) -> None:
        if sku not in self.lineas:
            raise KeyError(f"{sku} no esta en el carrito")
        if nueva_cantidad == 0:
            del self.lineas[sku]
            return
        self.lineas[sku].cantidad = nueva_cantidad

    def eliminar(self, sku: str) -> None:
        if sku in self.lineas:
            del self.lineas[sku]

    def aplicar_cupon(self, codigo: str) -> float:
        codigo_upper = codigo.upper()
        if codigo_upper not in self.CUPONES:
            raise ValueError("cupon invalido")
        self.cupon_aplicado = codigo_upper
        return self.CUPONES[codigo_upper]

    def subtotal(self) -> float:
        return sum(
            linea.cantidad * linea.precio_unitario_al_agregar
            for linea in self.lineas.values()
        )

    def impuestos(self) -> float:
        return self.subtotal() * self.IVA

    def descuento(self) -> float:
        if not self.cupon_aplicado:
            return 0.0
        pct = self.CUPONES[self.cupon_aplicado]
        return self.subtotal() * pct

    def total(self) -> float:
        return self.subtotal() + self.impuestos() - self.descuento()

    def confirmar(self, inventario: Dict[str, Producto]) -> Dict[str, float]:
        if self.confirmado:
            raise RuntimeError("carrito ya confirmado")
        # descontar stock
        for sku, linea in self.lineas.items():
            producto = inventario[sku]
            producto.stock -= linea.cantidad

        resumen = {
            "subtotal": self.subtotal(),
            "impuestos": self.impuestos(),
            "descuento": self.descuento(),
            "total": self.total(),
        }
        self.lineas.clear()
        self.confirmado = True
        return resumen

    def esta_vigente(self) -> bool:
        return (time.time() - self.creado_en) < self.TTL_SEGUNDOS
