# Módulo 3: Lo que la IA No Prueba

**4 horas**

---

## Caso de apertura

Knight Capital perdió 440 millones de dólares en 45 minutos por un bug en código que tenía pruebas automáticas pasando. Nadie había ejecutado el flujo real de producción manualmente.

Versión más reciente: en 2024 un asistente de codificación popular estuvo propagando el mismo bug a múltiples desarrolladores simultáneamente. Los tests que generaba ese mismo agente validaban el código. Una tester humana que ejecutó el flujo como usuaria real lo encontró.

**Lo que tienen en común: los tests automáticos no mienten — solo cubren lo que saben cubrir. El problema es lo que no saben que no saben.**

---

## Tema 3.1 — Exploración y heurísticas humanas (2 horas)

Los tests generados por IA cubren muy bien el happy path que está escrito en la especificación. Lo que omiten sistemáticamente:

- Estados intermedios que nadie nombró (carrito semi-cargado, sesión con token expirado)
- Condiciones de carrera
- Secuencias no obvias: agregar → remover → agregar
- Valores de frontera que no aparecen en la especificación
- Combinaciones de campos que nadie pensó juntar

El QA humano tiene heurísticas — atajos cognitivos que guían la búsqueda donde la máquina no mira. Trabajamos con tres (adaptadas de James Bach y Michael Bolton):

**Familiaridad:** "ya vi este tipo de bug antes". Ejemplo: cualquier sistema con dinero → probar redondeo, signos, moneda.

**Riesgo:** "¿qué pasa si esto falla?". Ejemplo: checkout con pago duplicado → peor caso = demanda legal.

**Sospecha:** "algo huele raro aquí". Ejemplo: 8 condicionales anidados para una función "simple" → alguien no entendía el problema.

### La actividad (90 min)

El sistema bajo prueba es `ecommerce/carrito.py` — un módulo "generado por IA" con 7 bugs ocultos. La suite automática que viene con el código pasa al 100%.

**Misión:** "El sitio está en producción. Los tests pasan. Dos usuarios se quejaron esta semana. Encuentren al menos 5 bugs que no están en los tests. Tienen 60 minutos."

- **15 min:** revisar `test_carrito_auto.py` y listar hipótesis de qué NO está siendo probado. Sin tocar código todavía.
- **45 min:** exploración activa con bitácora (`bitacora_exploracion.md`). Aplicar las 3 heurísticas.
- **15 min:** puesta en común. Cada equipo reporta 1 bug y la heurística que los llevó. El resto evalúa si convence.
- **15 min:** escribir los tests nuevos. Deben fallar contra el código actual.

### Entregable 3.1

- `bitacora_exploracion.md` completa (una por equipo)
- `tests/test_carrito_exploracion.py` con al menos 5 pruebas que fallan en el código buggy

---

## Tema 3.2 — UX de error (2 horas)

Un sistema con IA falla de formas que los sistemas tradicionales no:

- Timeout del modelo subyacente
- API del proveedor de LLM caída
- JSON malformado en la respuesta
- Streaming cortado a la mitad
- Respuesta correcta pero tardó 2 minutos
- Respuesta que consumió 10× los tokens esperados

El QA moderno no solo prueba funcionalidad: prueba la **experiencia de error**. Una mala UX en un fallo genera pérdida de confianza, tickets de soporte, y usuarios que recargan la página multiplicando el costo de API.

| | Mala UX | Buena UX |
|---|---|---|
| Mensaje | "Error 504" | "El asistente está tomando más tiempo del habitual. Intentamos reconectar." |
| Acción disponible | Ninguna | Reintentar / Hablar con un humano |
| Estado del trabajo | Se pierde | El borrador se guarda localmente |
| Fallback | Pantalla en blanco | Modo degradado con búsqueda por palabras |

### La actividad (90 min)

El sistema bajo prueba es `ux_errores/servicio_ia.py` — un mini servicio que simula 5 modos de fallo. El cliente `cliente_chat.py` los expone con mensajes deliberadamente malos.

**Misión:** "Eres QA UX Lead. Documenta los 5 escenarios de fallo, propone el rediseño para cada uno, y escribe los tests que verifiquen que el nuevo mensaje se muestre correctamente."

- **20 min:** el docente dispara los 5 escenarios en vivo. Los estudiantes anotan qué sienten como usuarios.
- **40 min:** rediseño por equipo. Cada equipo toma 1 escenario y propone: nuevo mensaje, acciones disponibles, comportamiento técnico (retry, timeout, fallback).
- **30 min:** implementación + tests que validan el nuevo comportamiento.

### Entregable 3.2

`servicio_ia_mejorado.py` + `tests/test_ux_errores.py`.

---

## Preguntas de cierre

1. ¿Se puede entrenar un agente para descubrir bugs por exploración heurística, o es genuinamente irreductible a un modelo? Argumenta.
2. Un bug que un humano encuentra en 10 minutos de exploración tomaría 100 horas de fuzzing automático. ¿Cuál usar?
3. Diseña una heurística propia basada en tu experiencia. Dale un nombre, una definición y un caso donde la apliques.
