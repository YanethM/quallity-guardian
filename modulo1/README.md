# Módulo 1: Pruebas para Código Generado por IA

**4 horas**

---

## Caso de apertura

¿Recuerdan el caso del chatbot de Air Canada? Inventó una política de descuento que no existía, el cliente la reclamó en tribunal, y la aerolínea perdió. No por mentir a propósito — sino porque el modelo generó algo que sonaba plausible y nadie lo verificó contra la especificación real.

La pregunta que abre el módulo: **¿cómo se prueba un sistema cuya respuesta puede ser funcional, coherente, gramaticalmente impecable — y completamente inventada?**

---

## Tema 1.1 — Alucinaciones funcionales (2 horas)

Una **alucinación funcional** es código que compila, pasa los smoke tests, se ve razonable — y está mal. No de forma obvia. Las formas más comunes:

- Llamar una API que no existe o que cambió de firma
- Invertir un operador (`>=` donde va `<=`)
- "Completar" una regla de negocio que no estaba en el prompt — el modelo elige por probabilidad
- Usar una constante que suena correcta pero es inventada (tasas, límites, códigos)

Estos errores no los atrapa el linter. No los atrapa un test que le pedimos al mismo LLM que generara. Solo los encuentra quien prueba contra la **especificación real**, no contra el código.

> **Regla de oro:** "Las pruebas contra código son teatro. Las pruebas contra especificación son QA."

### El artefacto

`codigo/procesador_reclamos.py` — un procesador de reclamos de seguro vehicular "generado por un LLM". Tiene 5 bugs ocultos. El estudiante recibe también `codigo/especificacion.md` con las reglas de negocio reales.

El estudiante **no sabe cuántos bugs hay ni dónde están**.

### La actividad (90 min)

**Misión:** "Este código pasa todos los tests que venían con él. Lo desplegaron el lunes. El martes, un cliente recibió un pago mayor de lo que correspondía. Encuentren todos los bugs antes del viernes."

- **20 min:** lectura en parejas. Mapear la especificación contra el código línea por línea. Anotar sospechas. **Prohibido ejecutar todavía.**
- **30 min:** escribir pruebas en pytest que validen cada regla de la especificación de forma aislada. El docente recorre los equipos y distingue quién está probando el código de quién está probando la especificación.
- **25 min:** ejecutar. Cada fallo = un bug. Redactar el parche mínimo que lo resuelve sin romper el resto.
- **15 min:** puesta en común. Gana el equipo con más bugs encontrados y menos falsos positivos.

Hay versión en Java también (`codigo/ProcesadorReclamos.java` + `tests/ProcesadorReclamosTest.java`) para equipos que prefieran ese track.

### Preguntas de cierre

1. Tres de los cinco bugs pasan desapercibidos en una revisión visual rápida. ¿Por qué un LLM los genera? ¿Qué patrones en sus datos de entrenamiento los favorecen?
2. Si el mismo código se hubiera generado con un prompt diferente, ¿los bugs serían los mismos? ¿Cómo diseñarías un experimento para saberlo?
3. ¿Cuál de los bugs NO habría generado un humano escribiendo el código desde cero? Ese es el más peligroso en vibecoding.

---

## Tema 1.2 — Consistencia de prompt a código (2 horas)

El mismo LLM, ante el mismo prompt, puede generar código funcionalmente distinto en cada corrida. A veces por temperatura, a veces porque un sinónimo en el enunciado cambia el patrón que el modelo activa.

Lo que el QA moderno prueba no es "el código" — prueba **la equivalencia funcional entre versiones**. Si dos implementaciones del mismo prompt divergen en un caso límite, al menos una está mal. Esa divergencia se convierte en el oráculo.

### La actividad (90 min)

**Misión:** "Tu equipo debe implementar `calcular_puntaje_credito(historial)`. Tres colaboradores IA recibieron prompts distintos. Entregaron tres funciones. Las tres devuelven un entero entre 300 y 850. ¿Son equivalentes?"

- **10 min:** el docente muestra los 3 prompts (`codigo/prompts_consistencia.md`) y las 3 implementaciones (`version_a.py`, `version_b.py`, `version_c.py`).
- **20 min:** los equipos predicen qué casos podrían diferenciar las versiones. **Escrito antes de ejecutar.**
- **40 min:** construir una suite con `hypothesis` que detecte divergencias sin conocer la respuesta correcta — usando oráculo por votación mayoritaria y por propiedades invariantes.
- **20 min:** corrida con 1000+ casos generados. Cada equipo reporta cuántos divergieron y qué invariantes se violaron.

### Entregable

`tests/test_equivalencia.py` que:
- Genera casos con hypothesis
- Compara las 3 versiones en cada caso
- Reporta divergencias de forma estructurada (no solo assertions que explotan)
- Verifica al menos 3 propiedades invariantes: monotonía, idempotencia, rango de salida

---

## Archivos del módulo

| Archivo | Qué es |
|---|---|
| `codigo/especificacion.md` | Especificación del procesador de reclamos |
| `codigo/procesador_reclamos.py` | Código con 5 bugs (para el estudiante) |
| `codigo/ProcesadorReclamos.java` | Misma función en Java |
| `codigo/prompts_consistencia.md` | Los 3 prompts del Tema 1.2 |
| `codigo/version_a.py`, `version_b.py`, `version_c.py` | Las 3 implementaciones |
| `tests/test_procesador_reclamos.py` | Plantilla pytest |
| `tests/ProcesadorReclamosTest.java` | Plantilla JUnit |
| `tests/test_equivalencia.py` | Plantilla hypothesis |
| `solucion/README.md` | Solucionario docente (los 5 bugs) |
| `solucion/procesador_reclamos_fix.py` | Código corregido |
| `solucion/test_procesador_reclamos_completo.py` | Suite de referencia |

---

## Rúbrica

| Criterio | Peso | Excelente | Aceptable | Insuficiente |
|---|---|---|---|---|
| Bugs detectados | 35% | Los 5 con reproducción | 3-4 | Menos de 3 |
| Calidad de las pruebas | 25% | Contra especificación, AAA claro | Correctas pero acopladas al código | Solo replican el código |
| Equivalencia (Tema 1.2) | 25% | hypothesis con 3+ invariantes | 1-2 invariantes | Sin hypothesis |
| Debrief | 15% | Explica por qué el LLM generó cada bug | Causa genérica | Sin reflexión |
