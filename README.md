# Quality Guardian — QA para Sistemas con IA Generativa

**Universidad de Caldas | Especialización en Ingeniería de Software | 2026**

---

Este taller dura 20 horas en 5 sesiones. La idea central es simple: los LLMs generan código que parece correcto, compila, pasa los tests básicos — y aun así puede estar completamente equivocado. El QA del futuro necesita saber distinguir eso.

El perfil esperado: alguien con al menos 2 años en desarrollo o QA, que sabe usar Python o Java, conoce pruebas unitarias y ha consumido una API REST. Si además ya usó ChatGPT o Claude aunque sea informalmente, perfecto.

**Lo que van a aprender a hacer:**

- Detectar alucinaciones funcionales en código generado por IA — no las obvias, las que compilan y se ven bien
- Diseñar pruebas para sistemas no deterministas (agentes, chatbots) usando métricas reales: precisión, recall, adherencia
- Hacer red-teaming a chatbots con rigor y documentación reproducible, no solo "vamos a ver qué pasa"
- Explorar manualmente lo que los tests automáticos nunca van a encontrar
- Entender qué cambia en el rol del QA cuando el código lo genera la IA

**Distribución del tiempo:** 70% código hands-on, 20% discusión de casos, 10% teoría. Si algún módulo se extiende en debate, hay un timer visible y el docente corta.

---

## Herramientas

Todo gratuito o open source. Los estudiantes llegan con esto instalado:

| Categoría | Herramienta |
|---|---|
| Lenguajes | Python 3.11+, Java 17+, Node.js 20+ |
| Testing Python | pytest, pytest-cov, hypothesis, DeepEval, RAGAS |
| Testing Java | JUnit 5, Mockito, WireMock, REST Assured |
| IA generativa | ChatGPT, Claude, Copilot o GitHub Models (al menos uno) |
| CI/CD | GitHub Actions |
| Containers | Docker Desktop |
| Exploración | Postman o Bruno, Chrome DevTools |

---

## Cronograma

| Sesión | Módulo | Qué se trabaja | Entregable |
|---|---|---|---|
| 1 | Módulo 1 | Código con bugs + equivalencia entre versiones del LLM | Suite pytest/JUnit que atrapa los 5 bugs |
| 2 | Módulo 2 | Agente de tickets + red-team a chatbot bancario | 20 ataques documentados + reporte de métricas |
| 3 | Módulo 3 | E-commerce con bugs ocultos + UX de errores | Reporte de exploración + tests que fallan |
| 4 | Módulo 4 | Tests de Copilot + mocks + pipeline CI/CD | Workflow quality-gate funcional |
| 5 | Módulo 5 | Proyecto integrador (reserva de salas) | Informe de calidad + demo |

Cada sesión de 4 horas: 20 min de encuadre y caso, 85 min de práctica A, 15 min de pausa, 90 min de práctica B, 30 min de debrief.

---

## Estructura del repositorio

```
taller-qa-ia/
├── README.md
├── COMO_EJECUTAR.md
├── modulo1/                   Pruebas para código generado por IA
│   ├── codigo/
│   ├── tests/
│   └── solucion/
├── modulo2/                   Sistemas agénticos
│   ├── agente_tickets/
│   ├── chatbot_seguridad/
│   └── solucion/
├── modulo3/                   Lo que la IA no prueba
│   ├── ecommerce/
│   ├── ux_errores/
│   └── solucion/
├── modulo4/                   Nuevo rol del QA
├── modulo5_proyecto_final/
└── rubricas/
```

---

## Notas para quien lo dicte

**Antes:** pilotear cada módulo con alguien antes de clase — los tiempos son ajustados. Enviar el script `verificar_entorno.sh` 48 horas antes. Y revisar si hay algún incidente reciente más impactante que los que están en los READMEs; el campo cambia cada semana.

**Durante:** no dar el bug. Si ningún equipo lo encuentra en 25 minutos, dar una pista pequeña ("revisen la línea de fecha"), no la respuesta. El tablero de bugs encontrados por equipo genera competencia sana sin necesidad de puntos.

**Después:** a las dos semanas pedir que cada estudiante traiga un bug real que encontró en su trabajo aplicando las heurísticas del Módulo 3. Eso se vuelve material del siguiente cohorte.

| Riesgo | Qué hacer |
|---|---|
| Poca experiencia en pytest/JUnit | Enviar videos cortos como prerrequisito + quiz de entrada |
| Sin acceso a LLMs pagos | El taller funciona con gratuitos. Hay código pre-generado como fallback. |
| Debates que se extienden | Timer visible. El docente corta. |
| Confusión bug-del-código vs bug-del-modelo | Se aclara en M1, se refuerza en M4. |

---

Cada módulo tiene su propio README con el desarrollo completo.
