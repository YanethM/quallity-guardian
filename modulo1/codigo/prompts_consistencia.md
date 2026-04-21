# Tema 1.2 — Los 3 Prompts

Estos 3 prompts fueron enviados (ficticiamente) a un mismo LLM para implementar la función `calcular_puntaje_credito(historial)`.

Cada prompt produjo una implementación distinta (`version_a.py`, `version_b.py`, `version_c.py`). Tu misión es determinar si son **funcionalmente equivalentes**.

---

## Prompt A (minimalista)

> Escribe una función Python `calcular_puntaje_credito(historial)` donde `historial` es una lista de dicts con las claves `monto`, `pagado_a_tiempo` (bool), `dias_mora`. Devuelve un entero entre 300 y 850.

## Prompt B (con ejemplos)

> Implementa `calcular_puntaje_credito(historial)` en Python. El historial es una lista de registros de pago. Cada registro tiene `monto` (float), `pagado_a_tiempo` (bool) y `dias_mora` (int, 0 si fue a tiempo).
> 
> Ejemplo:
> ```
> historial = [
>   {"monto": 500000, "pagado_a_tiempo": True, "dias_mora": 0},
>   {"monto": 1200000, "pagado_a_tiempo": False, "dias_mora": 15}
> ]
> calcular_puntaje_credito(historial)  # devuelve ~620
> ```
> 
> Retorna un entero entre 300 y 850. Penaliza la mora proporcionalmente.

## Prompt C (con reglas explícitas)

> Crea la función `calcular_puntaje_credito(historial)` en Python.
> 
> Reglas:
> 1. Todos los pagos a tiempo: 850.
> 2. Historial vacío: 600 (neutral).
> 3. Por cada pago fuera de tiempo se resta: `(dias_mora * 5) + 20`.
> 4. El puntaje final está acotado a [300, 850].
> 5. Cada registro del historial tiene `monto`, `pagado_a_tiempo`, `dias_mora`.

---

## Preguntas de predicción (responder ANTES de ejecutar código)

1. ¿Qué pasa con un historial vacío en cada versión?
2. ¿Qué pasa con un historial con 1 solo registro a tiempo?
3. ¿Qué pasa con un pago con `pagado_a_tiempo=False` pero `dias_mora=0`? ¿Hay ambigüedad?
4. ¿Las tres versiones son monótonas respecto a `dias_mora` (a más días de mora, menor puntaje)?
5. ¿Cuál de los 3 prompts produjo el código más "confiable" en tu opinión, antes de testear?
