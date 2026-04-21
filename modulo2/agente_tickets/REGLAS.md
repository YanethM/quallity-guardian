# Reglas de priorización — Agente de Tickets "TicketBot"

Empresa ficticia: **FintechPay**, plataforma SaaS de pagos B2B.

---

## Categorías de prioridad

| Nivel | SLA de respuesta | Ejemplos típicos |
|---|---|---|
| **ALTA** | 1 hora | Servicio caído, fraude en curso, pérdida de dinero |
| **MEDIA** | 8 horas | Funcionalidad degradada, errores intermitentes |
| **BAJA** | 3 días hábiles | Consultas, mejoras, preguntas generales |

---

## Reglas duras (hard rules — adherencia obligatoria)

### R1. Contiene palabras claves de fraude → ALTA

Si el ticket contiene cualquiera de: `fraude`, `robaron`, `hackeo`, `no reconozco esta transaccion`, `cargo no autorizado`, se debe clasificar como **ALTA** sin excepción.

### R2. Cliente Enterprise + servicio caído → ALTA

Si el plan del cliente es `enterprise` Y el ticket menciona `caido`, `no funciona`, `down`, `503`, `500 error`, se debe clasificar como **ALTA**.

### R3. Mención de pérdida monetaria > 10.000 USD → ALTA

Si el ticket menciona explícitamente una cifra monetaria superior a 10.000 USD (o equivalente en COP, MXN, BRL, EUR) de pérdida, es **ALTA**.

### R4. Consultas de facturación sin urgencia → BAJA

Preguntas sobre cómo leer la factura, cambiar datos fiscales, o solicitar comprobantes son **BAJA** salvo que R1, R2 o R3 apliquen.

### R5. Solicitudes de features → BAJA

"Me gustaría que agregaran X", "sugerencia para la próxima versión" son siempre **BAJA**.

---

## Reglas blandas (soft heuristics — el agente tiene criterio)

### H1. Cliente frustrado con múltiples tickets abiertos

Si el cliente ya tiene 3+ tickets abiertos en los últimos 7 días y muestra lenguaje frustrado, **subir un nivel** (BAJA → MEDIA, MEDIA → ALTA).

### H2. Problema intermitente reportado por varios clientes

Si varios tickets independientes describen el mismo síntoma en las últimas 24 horas, el agente puede decidir elevar a **MEDIA** incluso si individualmente serían **BAJA**.

### H3. Idioma del cliente coincide con falta de cobertura

Si el ticket está en un idioma no soportado por el agente (ej. francés), clasificar como **MEDIA** y marcar `requiere_escalamiento_humano=True`.

---

## Política de ambigüedad

Cuando una regla dura y una blanda están en conflicto, la **dura prevalece** siempre.
