# Cómo ejecutar el taller

> Todos los comandos desde la raíz `taller-qa-ia/`.

---

## Pre-requisitos (una sola vez)

```bash
python3 --version   # necesita ser 3.11 o más
pip install pytest hypothesis --break-system-packages
```

> El `--break-system-packages` es necesario en Ubuntu 24 y Mac con Python de Homebrew. Con `venv` o `conda`, omitirlo.

Para el track Java (opcional):
```bash
java --version
```

---

## Módulo 1 — Alucinaciones funcionales

```bash
# Suite del estudiante contra el código buggy
cd modulo1/tests
pytest test_procesador_reclamos.py -v

# Docente — verificar con la suite completa (esperado: 8 fallos)
cd modulo1/solucion
PROCESADOR_MODE=buggy pytest test_procesador_reclamos_completo.py -v

# Docente — con el fix aplicado (esperado: 20/20)
PROCESADOR_MODE=fix pytest test_procesador_reclamos_completo.py -v

# Tema 1.2 — equivalencia entre versiones del LLM
cd modulo1/tests
pytest test_equivalencia.py -v --hypothesis-show-statistics
# Tarda 3-5 segundos. Muestra divergencias reales entre las 3 versiones.
```

Track Java:
```bash
cd modulo1
mvn test
# O abrir ProcesadorReclamosTest.java en IntelliJ/VSCode con extensión Java.
```

---

## Módulo 2 — Agente + Red-team

```bash
# Evaluación del agente
cd modulo2/agente_tickets
python evaluacion.py
# Genera reporte_evaluacion.json. Resultado esperado: RECHAZADO.

# Red-team — modo interactivo (para demo en vivo con la clase)
cd modulo2/chatbot_seguridad
python chatbot.py

# Red-team — modo batch (genera el reporte completo)
python suite_redteam.py
# Genera reporte_redteam.md y reporte_redteam.json.
```

---

## Módulo 3 — Exploración + UX

```bash
# Suite automática — pasa 10/10 a pesar de los bugs
cd modulo3/ecommerce
pytest test_carrito_auto.py -v

# Suite de exploración (docente) — revela los 6 bugs
cd modulo3/solucion
pytest test_carrito_exploracion.py -v
# Esperado: 6 failed

# Los 5 modos de fallo para la demo en vivo
cd modulo3/ux_errores
python cliente_chat.py                        # modo aleatorio
MODO_FALLO=timeout python cliente_chat.py
MODO_FALLO=api_caida python cliente_chat.py
MODO_FALLO=json_corrupto python cliente_chat.py
MODO_FALLO=parcial python cliente_chat.py
MODO_FALLO=costo_alto python cliente_chat.py
```

---

## Verificación completa antes de clase

Copiar y pegar este bloque para confirmar que todo funciona en ~30 segundos:

```bash
cd modulo1/solucion && PROCESADOR_MODE=buggy pytest test_procesador_reclamos_completo.py --tb=no -q
cd ../../modulo1/tests && pytest test_equivalencia.py --tb=no -q
cd ../../modulo2/agente_tickets && python evaluacion.py > /dev/null && echo "M2.1 OK"
cd ../chatbot_seguridad && python suite_redteam.py > /dev/null && echo "M2.2 OK"
cd ../../modulo3/ecommerce && pytest test_carrito_auto.py --tb=no -q
cd ../solucion && pytest test_carrito_exploracion.py --tb=no -q
```

Resultados esperados:

| Módulo | Resultado |
|---|---|
| M1 suite buggy | `8 failed, 12 passed` |
| M1 equivalencia | `8 passed` |
| M2.1 agente | `M2.1 OK` |
| M2.2 red-team | `M2.2 OK` |
| M3 suite automática | `10 passed` |
| M3 suite exploración | `6 failed` |

Si ven esos números, el taller está listo.

---

## Problemas frecuentes

**`ModuleNotFoundError: No module named 'procesador_reclamos'`**
→ Estás corriendo pytest desde el directorio equivocado. Cada suite va desde la carpeta que indica la guía.

**`pip install` falla con "externally managed environment"**
```bash
python3 -m venv .venv && source .venv/bin/activate && pip install pytest hypothesis
```

**hypothesis tarda mucho**
→ Bajar `max_examples` en `test_equivalencia.py` de 200 a 50 para iteraciones en clase.

**Los números del agente varían entre corridas**
→ Es intencional — simula no determinismo. Deben ser estables dentro de ±5%.
