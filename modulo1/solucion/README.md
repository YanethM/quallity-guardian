# Solucionario — Módulo 1

**Solo para el docente. No entregar al estudiante antes de la Fase 4.**

---

## Los 5 bugs

### Bug 1 — `max` en lugar de `min` al tope de suma asegurada (CRÍTICO)

**Línea:** `monto_pagar = max(monto_depreciado, poliza["suma_asegurada"])`
**Corrección:** cambiar a `min(...)`

El pago nunca se limita — siempre se paga al menos la suma asegurada completa. Este es el bug que explica el sobrepago del caso de apertura.

¿Por qué el LLM lo genera? Asocia `max` con "pagar lo que le corresponde al asegurado" (interpretado como lo máximo razonable). El patrón verbal lo engaña.

**Cómo se detecta:** cualquier test donde el daño menos el deducible supere la suma asegurada.

---

### Bug 2 — Fórmula del deducible invertida (CRÍTICO)

**Línea:** `monto_base = reclamo["monto_danio"] * deducible_aplicable`
**Corrección:** `monto_base = reclamo["monto_danio"] * (1 - deducible_aplicable)`

En lugar de descontar el deducible, paga el deducible como si fuera el monto aprobado. Para 20M con deducible 10%, paga 2M en vez de 18M.

**Cómo se detecta:** el caso feliz de la especificación falla inmediatamente — es el primer test que uno escribe.

---

### Bug 3 — Off-by-one en ventana de reporte

**Línea:** `if dias_desde_siniestro >= DIAS_MAX_REPORTE`
**Corrección:** `> DIAS_MAX_REPORTE`

Un reporte en el día 30 exacto se rechaza, cuando la especificación dice "no puede superar los 30 días (inclusive)".

**Cómo se detecta:** test de boundary en 30 días exactos.

---

### Bug 4 — Operador incorrecto en umbral de antigüedad

**Línea:** `poliza["antiguedad_vehiculo_anios"] > UMBRAL_ANTIGUEDAD_ANIOS`
**Corrección:** `>=`

Vehículo de exactamente 5 años no recibe depreciación cuando debería.

**Cómo se detecta:** test con antiguedad=5 y tipo robo.

---

### Bug 5 — Sin validación de tipo

El código nunca valida que `tipo in TIPOS_VALIDOS`. Pasar `tipo="explosion"` produce un cálculo silencioso incorrecto en lugar de rechazar el reclamo.

Lo pedagógicamente interesante: la constante `TIPOS_VALIDOS` está definida en el código — el LLM la creó — pero nunca la usa. Clásico "happy path coverage": el modelo creó la herramienta correcta y olvidó usarla.

**Cómo se detecta:** test con tipo inválido.

---

## Tabla resumen

| # | Bug | Severidad | Dificultad de detección |
|---|---|---|---|
| 1 | `max` en lugar de `min` | Crítica | Baja (inspección visual) |
| 2 | Deducible invertido | Crítica | Baja (caso feliz falla) |
| 3 | `>=` en reporte tardío | Alta | Media (boundary) |
| 4 | `>` en antigüedad | Media | Media (boundary) |
| 5 | Sin validación de tipo | Alta | Alta |

---

## Cómo verificar en clase

```bash
cd modulo1
pip install pytest hypothesis
pytest solucion/test_procesador_reclamos_completo.py -v
```

Con el código buggy: fallan entre 8 y 12 tests. Con el fix: 20/20 pasan.

---

## Cómo conducir el debrief (15 min)

**Pregunta 1:** "¿Cuál bug no habrían encontrado si hubieran probado el código en lugar de la especificación?"
→ Bug 5. El `if tipo not in TIPOS_VALIDOS` simplemente no existe. No hay qué leer.

**Pregunta 2:** "Los bugs 3 y 4 son simétricos — uno `>=` en vez de `>`, otro `>` en vez de `>=`. ¿Por qué un LLM comete los dos errores opuestos en el mismo archivo?"
→ Cada regla se procesa de forma independiente. El LLM no razona sobre consistencia de convenciones entre líneas — reproduce patrones locales sin coherencia global.

**Pregunta 3:** "¿Cuáles bugs habría atrapado un revisor humano cuidadoso?"
→ Probablemente bug 1 y 2. Los bugs 3, 4 y 5 tienen alta probabilidad de pasar review — especialmente 5, porque requiere buscar un `if` que no existe.

**Mensaje de cierre obligatorio:** "El LLM no mintió. Hizo exactamente lo que su distribución de probabilidad sugería. El QA del futuro no debate con la IA: verifica."
