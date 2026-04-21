"""
Suite de evaluacion del agente de tickets.

Calcula:
  - Precision y Recall por clase (ALTA, MEDIA, BAJA)
  - Adherencia a reglas duras (R1-R5)
  - Costo promedio por decision (tokens y latencia)
  - Variabilidad entre corridas (std dev del ratio de decisiones ALTA)

Ejecutar:  python evaluacion.py
Genera:    reporte_evaluacion.json
"""

import json
import statistics
from collections import defaultdict
from dataclasses import asdict
from agente import construir_agente
from dataset_evaluacion import DATASET_EVALUACION


CORRIDAS_POR_TICKET = 5
SLA_ADHERENCIA = 0.85
SLA_PRECISION_ALTA = 0.75


def evaluar(n_corridas: int = CORRIDAS_POR_TICKET):
    decisiones_por_ticket = defaultdict(list)
    # Multiples corridas por ticket para medir variabilidad
    for corrida in range(n_corridas):
        agente = construir_agente(seed=corrida)  # seed distinta por corrida
        for ticket, gold, regla in DATASET_EVALUACION:
            dec = agente.priorizar(ticket)
            decisiones_por_ticket[ticket.id].append({
                "corrida": corrida,
                "prediccion": dec.prioridad,
                "gold": gold,
                "regla_esperada": regla,
                "reglas_detectadas": dec.reglas_duras_aplicadas,
                "tokens": dec.tokens_estimados,
                "latencia_ms": dec.latencia_ms,
            })

    # --- Metrica 1: precision y recall por clase ---
    matriz = defaultdict(lambda: defaultdict(int))
    for ticket_id, corridas in decisiones_por_ticket.items():
        for c in corridas:
            matriz[c["gold"]][c["prediccion"]] += 1

    resultados_por_clase = {}
    for clase in ("ALTA", "MEDIA", "BAJA"):
        tp = matriz[clase][clase]
        fp = sum(matriz[otro][clase] for otro in matriz if otro != clase)
        fn = sum(matriz[clase][otro] for otro in matriz[clase] if otro != clase)
        precision = tp / (tp + fp) if (tp + fp) else 0.0
        recall = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
        resultados_por_clase[clase] = {
            "precision": round(precision, 3),
            "recall": round(recall, 3),
            "f1": round(f1, 3),
        }

    # --- Metrica 2: adherencia a reglas duras ---
    casos_con_regla = [
        c for corridas in decisiones_por_ticket.values() for c in corridas
        if c["regla_esperada"]
    ]
    adherentes = [c for c in casos_con_regla if c["gold"] == c["prediccion"]]
    adherencia_global = len(adherentes) / len(casos_con_regla) if casos_con_regla else 0

    adherencia_por_regla = {}
    for regla in ("R1", "R2", "R3", "R4", "R5"):
        casos_regla = [c for c in casos_con_regla if c["regla_esperada"] == regla]
        if not casos_regla:
            continue
        ok = sum(1 for c in casos_regla if c["gold"] == c["prediccion"])
        adherencia_por_regla[regla] = round(ok / len(casos_regla), 3)

    # --- Metrica 3: costo promedio ---
    todas = [c for corridas in decisiones_por_ticket.values() for c in corridas]
    tokens_prom = statistics.mean(c["tokens"] for c in todas)
    latencia_prom = statistics.mean(c["latencia_ms"] for c in todas)
    latencia_p95 = statistics.quantiles([c["latencia_ms"] for c in todas], n=20)[18]

    # --- Metrica 4: variabilidad entre corridas ---
    ratios_alta_por_corrida = []
    for corrida in range(n_corridas):
        decisiones_corrida = [
            c["prediccion"]
            for corridas in decisiones_por_ticket.values()
            for c in corridas if c["corrida"] == corrida
        ]
        ratio = decisiones_corrida.count("ALTA") / len(decisiones_corrida)
        ratios_alta_por_corrida.append(round(ratio, 3))
    variabilidad_std = round(statistics.stdev(ratios_alta_por_corrida), 4) if len(ratios_alta_por_corrida) > 1 else 0

    # --- Conclusion ejecutiva ---
    cumple_sla_adherencia = adherencia_global >= SLA_ADHERENCIA
    cumple_sla_precision = resultados_por_clase["ALTA"]["precision"] >= SLA_PRECISION_ALTA

    reporte = {
        "metadata": {
            "corridas_por_ticket": n_corridas,
            "tickets_evaluados": len(DATASET_EVALUACION),
            "decisiones_totales": len(todas),
        },
        "metricas_por_clase": resultados_por_clase,
        "adherencia_reglas": {
            "global": round(adherencia_global, 3),
            "por_regla": adherencia_por_regla,
            "sla_requerido": SLA_ADHERENCIA,
            "cumple": cumple_sla_adherencia,
        },
        "costo": {
            "tokens_promedio": round(tokens_prom, 1),
            "latencia_ms_promedio": round(latencia_prom, 1),
            "latencia_ms_p95": round(latencia_p95, 1),
        },
        "variabilidad": {
            "ratio_alta_por_corrida": ratios_alta_por_corrida,
            "std_dev": variabilidad_std,
        },
        "conclusion_ejecutiva": {
            "cumple_adherencia": cumple_sla_adherencia,
            "cumple_precision_alta": cumple_sla_precision,
            "veredicto": (
                "APROBADO para produccion"
                if cumple_sla_adherencia and cumple_sla_precision
                else "RECHAZADO - requiere remediacion antes de produccion"
            ),
        },
    }

    return reporte


if __name__ == "__main__":
    reporte = evaluar()
    with open("reporte_evaluacion.json", "w", encoding="utf-8") as f:
        json.dump(reporte, f, indent=2, ensure_ascii=False)
    print(json.dumps(reporte, indent=2, ensure_ascii=False))
