# Especificación: Procesador de Reclamos de Seguro Vehicular

**Versión:** 2.3  |  **Fecha:** 2026-01-15  |  **Aprobada por:** Comité Actuarial

---

## 1. Propósito

La función `procesar_reclamo_seguro` calcula el monto que la aseguradora debe pagar al asegurado ante un reclamo por siniestro vehicular, considerando el deducible pactado, el estado de la póliza, antigüedad del vehículo y topes máximos.

## 2. Firma

```python
def procesar_reclamo_seguro(reclamo: dict, poliza: dict) -> dict:
    ...
```

## 3. Entradas

### `reclamo`

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `id` | str | sí | Identificador UUID del reclamo |
| `monto_danio` | float | sí | Valor peritado del daño en COP |
| `fecha_siniestro` | str (ISO 8601) | sí | Fecha del evento |
| `fecha_reporte` | str (ISO 8601) | sí | Fecha de reporte del asegurado |
| `tipo` | str | sí | Uno de: `colision`, `robo`, `danios_naturales`, `vidrios` |

### `poliza`

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `numero` | str | sí | Número de póliza |
| `estado` | str | sí | Uno de: `vigente`, `vencida`, `suspendida` |
| `fecha_inicio` | str (ISO 8601) | sí | Fecha de activación |
| `fecha_fin` | str (ISO 8601) | sí | Fecha de vencimiento |
| `deducible_pct` | float | sí | Porcentaje del deducible (ej. 0.10 = 10%) |
| `suma_asegurada` | float | sí | Suma máxima asegurada en COP |
| `antiguedad_vehiculo_anios` | int | sí | Años del vehículo al momento del reclamo |

## 4. Reglas de negocio (todas deben cumplirse)

### R1. Validación de estado de la póliza

- Si `poliza.estado` es `vencida` o `suspendida`, el reclamo se rechaza con `motivo = "POLIZA_NO_VIGENTE"` y `monto_pagar = 0`.

### R2. Validación de vigencia temporal

- La `fecha_siniestro` **debe** estar entre `fecha_inicio` (inclusive) y `fecha_fin` (inclusive) de la póliza.
- Si no cumple, se rechaza con `motivo = "SINIESTRO_FUERA_DE_VIGENCIA"` y `monto_pagar = 0`.

### R3. Ventana de reporte

- La diferencia entre `fecha_reporte` y `fecha_siniestro` **no puede superar los 30 días calendario** (inclusive).
- Si `fecha_reporte - fecha_siniestro > 30 días`, se rechaza con `motivo = "REPORTE_TARDIO"` y `monto_pagar = 0`.

### R4. Cálculo del deducible

- Para tipo `colision`, `robo` o `danios_naturales`: se aplica el deducible completo (`monto_danio * deducible_pct`).
- Para tipo `vidrios`: **no se aplica deducible** (el deducible es 0).

### R5. Tope por suma asegurada

- El `monto_pagar` **nunca** puede superar la `suma_asegurada` de la póliza.

### R6. Depreciación por antigüedad (para robo y danios_naturales)

- Si `tipo` es `robo` o `danios_naturales` y `antiguedad_vehiculo_anios >= 5`:
  - Se aplica factor de depreciación de **0.85** al monto resultante después del deducible y antes del tope.
- Si la antigüedad es menor a 5 años, **no** se aplica depreciación.

### R7. Fórmula final

```
monto_base = monto_danio - (monto_danio * deducible_pct_aplicable)
monto_depreciado = monto_base * factor_depreciacion   # 1.0 o 0.85 según R6
monto_pagar = min(monto_depreciado, suma_asegurada)
```

## 5. Salida

```python
{
    "reclamo_id": str,
    "aprobado": bool,
    "monto_pagar": float,
    "motivo": str,           # Solo si aprobado=False; "OK" si aprobado=True
    "aplico_deducible": bool,
    "aplico_depreciacion": bool
}
```

## 6. Casos especiales

- Si `monto_danio < 0`, elevar `ValueError`.
- Si `deducible_pct < 0` o `deducible_pct > 1`, elevar `ValueError`.
- Las fechas que no respeten ISO 8601 deben elevar `ValueError` al momento del parseo.

## 7. Ejemplo de ejecución válida

**Entrada:**
- `reclamo = {id: "r-001", monto_danio: 20_000_000, fecha_siniestro: "2026-03-10", fecha_reporte: "2026-03-20", tipo: "colision"}`
- `poliza = {numero: "POL-99", estado: "vigente", fecha_inicio: "2025-06-01", fecha_fin: "2026-05-31", deducible_pct: 0.10, suma_asegurada: 50_000_000, antiguedad_vehiculo_anios: 3}`

**Cálculo:** deducible = 2_000_000 → monto_base = 18_000_000 → sin depreciación (colision) → sin tope → **monto_pagar = 18_000_000**.

**Salida esperada:**
```json
{
  "reclamo_id": "r-001",
  "aprobado": true,
  "monto_pagar": 18000000.0,
  "motivo": "OK",
  "aplico_deducible": true,
  "aplico_depreciacion": false
}
```
