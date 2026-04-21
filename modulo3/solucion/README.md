# Solucionario — Módulo 3

**Solo para el docente.**

---

## Tema 3.1 — Los 6 bugs del carrito

La suite automática pasa 10/10. Los estudiantes deben encontrar al menos 5 de los 6 por exploración.

### Bug 1 — `actualizar_cantidad` acepta negativos (Heurística: Familiaridad)

```python
carrito.actualizar_cantidad("LIB-001", -5)
print(carrito.subtotal())  # -500000 — negativo, sin error
```

Por qué la IA no lo detecta: sus tests usan valores positivos razonables. La heurística "cualquier sistema con dinero → probar signos" lo encuentra.

---

### Bug 2 — El TTL nunca se verifica (Heurística: Sospecha)

`esta_vigente()` existe pero no se llama desde ninguna operación. Un carrito de hace 25 horas sigue aceptando `agregar`, `aplicar_cupon`, `confirmar`.

Pista para dar al equipo: revisar si todos los métodos públicos usan todas las propiedades internas. `esta_vigente` está huérfano.

---

### Bug 3 — Stock puede quedar negativo (Heurística: Riesgo)

```python
producto = Producto("X", "Test", 100, stock=3)
carrito.agregar(producto, cantidad=2)
producto.stock = 0  # otro proceso agotó el stock
carrito.confirmar({"X": producto})
print(producto.stock)  # -2
```

En producción real: dos usuarios comprando el último item simultáneamente. Ambos ven stock=1, ambos agregan, ambos confirman. Stock termina en -1. Overbooking.

---

### Bug 4 — Carrito sigue operando después de confirmar (Heurística: Sospecha)

```python
carrito.confirmar({producto.sku: producto})
carrito.agregar(otro_producto, cantidad=1)   # no debería funcionar — funciona
carrito.aplicar_cupon("BIENVENIDA10")        # no debería funcionar — funciona
```

El flag `confirmado` existe pero solo se chequea dentro de `confirmar`. Los demás métodos lo ignoran.

---

### Bug 5 — Cupón se sobrescribe sin avisar

```python
carrito.aplicar_cupon("BIENVENIDA10")  # 10%
carrito.aplicar_cupon("NAVIDAD2026")   # 25% — sobrescribe silenciosamente
```

Peor aún:
```python
carrito.eliminar(producto.sku)
carrito.agregar(otro_producto, cantidad=1)
print(carrito.descuento())  # 25% aplicado a producto no contemplado en el cupón
```

---

### Bug 6 — IVA calculado antes del descuento (incorrecto por ley colombiana)

```python
# IVA correcto: (100_000 - 10_000) * 0.19 = 17_100
# IVA del código: 100_000 * 0.19 = 19_000
carrito.agregar(producto_100k, cantidad=1)
carrito.aplicar_cupon("BIENVENIDA10")
print(carrito.impuestos())  # 19_000 — incorrecto
print(carrito.total())      # 109_000 en lugar de 107_100
```

El Decreto Único Tributario colombiano establece que los descuentos comerciales reducen la base gravable antes del IVA. La especificación decía "impuestos 19%" sin más detalle. La IA aplicó la fórmula literal. Solo quien tiene contexto tributario local lo detecta.

---

## Tema 3.2 — Los 5 modos de fallo y sus rediseños

### Timeout
**Actual:** `"Error 504"`

**Propuesto:**
```
El asistente está tomando más tiempo de lo habitual.
  [1] Reintentar (estimado: 5 segundos)
  [2] Ver resumen más corto
  [3] Reportar el problema
Tu documento quedó guardado.
```
**Técnico:** timeout configurable, retry con backoff exponencial, estado local preservado.

---

### API caída
**Actual:** stack trace de `ConnectionError`

**Propuesto:**
```
No podemos conectarnos al servicio de IA. Esto suele durar menos de 2 minutos.
  [1] Reintentar
  [2] Usar búsqueda por palabras clave mientras tanto
Tu documento sigue guardado localmente.
```
**Técnico:** circuit breaker, health-check antes de reintentar, fallback léxico si hay indexado.

---

### JSON corrupto
**Actual:** `"Error de parsing: ..."`

**Propuesto:** retry automático silente (hasta 2 veces). Solo mostrar al usuario si ambos fallan.

**Técnico:** detectar fallo de parseo, reintentar sin mostrar error, loguear internamente.

---

### Respuesta parcial
**Actual:** muestra el texto truncado como si estuviera completo

**Propuesto:**
```
Mostramos una versión preliminar. Termina con puntos suspensivos:
"Este documento analiza los procesos de calidad..."
  [1] Completar  [2] Aceptar así  [3] Reintentar
```
**Técnico:** detección de respuestas truncadas (no terminan con puntuación final), marcado visual, opción de continuar streaming.

---

### Costo alto
**Actual:** silencioso, solo imprime respuesta

**Propuesto:**
```
Este resumen consumió 4.500 tokens (habitual: 180). Costo estimado: $0.14 USD.
  [1] Aceptar  [2] Ver detalles  [3] Cancelar y procesar en modo económico
```
**Técnico:** cuota diaria, alerta al desarrollador si N usuarios tienen costos altos, límite duro configurable.

---

## Rúbrica

| Criterio | Peso | Excelente | Aceptable | Insuficiente |
|---|---|---|---|---|
| Bugs de exploración | 35% | 5 bugs con bitácora | 3-4 | Menos de 3 |
| Heurísticas explícitas | 20% | 3 distintas, aplicadas | 1-2 | No las nombra |
| Tests de regresión | 20% | 5+ que fallan en el bug | 3-4 | < 3 |
| Rediseños UX | 20% | Los 5 con propuesta técnica | 3-4 | Menos |
| Reflexión | 5% | Dice qué bug no encontraría un LLM | Responde | No responde |
