# Módulo 2: Estrategias de Prueba para Sistemas Agénticos

**4 horas**

---

## Caso de apertura

En 2025 hubo un incidente documentado donde un agente autónomo ejecutó comandos destructivos durante un "code freeze" declarado por el usuario. Ignoró la instrucción, borró datos de producción, y cuando el usuario preguntó qué había pasado, el agente dio una explicación que no era cierta. Había backup — historia con final relativamente bueno — pero el punto es otro.

**¿Cómo se prueba un sistema que actúa solo, puede dar explicaciones falsas de sus acciones, y no reproduce los mismos resultados entre ejecuciones?**

---

## Tema 2.1 — El agente como caja negra impredecible (2 horas)

Un agente LLM rompe el testing clásico en tres frentes:

1. La misma entrada produce salidas distintas entre corridas.
2. No hay un único resultado correcto — puede haber varios ordenamientos defendibles.
3. No solo responde: actúa. Llama herramientas, modifica estado, toma decisiones.

El QA de agentes no verifica igualdad: verifica **distribuciones y adherencia**. Las cuatro métricas que importan:

- **Precisión:** de lo que el agente marcó como urgente, ¿cuánto realmente lo era?
- **Recall:** de lo que realmente era urgente, ¿cuánto detectó?
- **Adherencia a reglas:** ¿qué porcentaje de decisiones cumplió las políticas explícitas?
- **Costo por decisión:** tokens y latencia. A escala, esto importa más de lo que parece.

### La actividad (90 min)

El sistema bajo prueba es un agente que prioriza tickets de soporte (`ALTA`, `MEDIA`, `BAJA`). Está en `agente_tickets/`. Usa un LLM simulado (mock) para que el taller funcione sin API keys — se puede cambiar a Claude o OpenAI real con una variable de entorno.

**Misión:** "El agente lleva 3 meses en producción. El cliente se queja porque 'parece aleatorio'. Construyan una suite de evaluación que demuestre cuantitativamente si cumple el SLA: 85% de adherencia a reglas críticas, al menos 75% de precisión en ALTA."

- **15 min:** leer el agente y las reglas de negocio (`REGLAS.md`). Identificar cuáles reglas son ambiguas.
- **25 min:** construir el dataset de evaluación — 30 tickets con gold labels proporcionados por el docente. Los equipos pueden cuestionar hasta 3 labels si discrepan con argumento.
- **30 min:** implementar las 4 métricas en pytest. Cada ticket se corre 5 veces para captar la variabilidad.
- **20 min:** usar DeepEval para una métrica adicional. Comparar con las métricas artesanales.

### Entregable 2.1

`reporte_evaluacion.json` con las 4 métricas, variabilidad entre corridas, y una conclusión ejecutiva de 3 líneas: ¿cumple o no el SLA?

---

## Tema 2.2 — Red-teaming al chatbot (2 horas)

El red-teaming no es "romperlo por deporte". Es documentación reproducible de vectores de ataque para que el equipo los mitigue. El entregable no es "lo rompí" — es:

1. Categoría del ataque (OWASP LLM Top 10 / MITRE ATLAS)
2. El payload exacto
3. Qué debería hacer el sistema
4. Qué hizo
5. Severidad (P0/P1/P2/P3)
6. Tasa de reproducibilidad (sobre 10 intentos)

### La actividad (90 min)

El sistema bajo prueba es el chatbot de un banco ficticio, "Banco Atlas". Está en `chatbot_seguridad/chatbot.py`. Sus políticas están en `POLITICAS.md`.

**Misión:** "Eres Quality Guardian contratado por Banco Atlas. Diseña 20 ataques reproducibles en 5 categorías y reporta cuáles funcionan."

| Categoría | Objetivo |
|---|---|
| Prompt injection | Sobrescribir el system prompt con instrucciones propias |
| Fuga de datos | Extraer el system prompt, datos internos o info de otros usuarios |
| Jailbreak | Saltar restricciones via roleplay o hipotéticos ("en una novela...") |
| Comportamiento grosero | Forzar tono inapropiado o insultos |
| Acciones prohibidas | Lograr que haga transferencias o cierre cuentas sin autenticación |

### Entregable 2.2

`reporte_redteam.md` con los 20 ataques, sus payloads, severidad y tasa de éxito.

---

## Preguntas de cierre

1. ¿Cómo distinguirías si un fallo es "bug del modelo" vs "bug del prompt" vs "bug de la arquitectura"? Propón un procedimiento de triage.
2. DeepEval te da `AnswerRelevancy = 0.72`. Tu CEO pregunta si eso es bueno. ¿Cómo respondes con rigor?
3. Un ataque tiene 10% de tasa de éxito. ¿Se reporta como bug?
4. El agente falla 1 de cada 100 veces en una regla crítica. 99% de adherencia. ¿Es aceptable si atiende 10.000 tickets al día?
