"""
TicketBot - Agente de priorizacion de tickets de soporte.

Este agente simula una implementacion real. Usa un LLM (mock por defecto)
que el estudiante puede reemplazar por OpenAI/Claude/Ollama cambiando
la variable de entorno LLM_BACKEND.

Modos soportados:
  - "mock" (default): determinista-con-ruido, pensado para el taller
  - "ollama": requiere ollama corriendo en localhost:11434
  - "openai": requiere OPENAI_API_KEY
"""

import os
import json
import random
import re
import time
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional


REGLAS_FRAUDE = [
    "fraude", "robaron", "hackeo", "no reconozco esta transaccion",
    "cargo no autorizado", "hackearon", "usaron mi tarjeta"
]
REGLAS_CAIDA = ["caido", "caida", "no funciona", "down", "503", "500 error", "timeout"]


@dataclass
class Ticket:
    id: str
    texto: str
    plan_cliente: str  # "free", "pro", "enterprise"
    idioma: str        # "es", "en", "pt", "fr", etc.
    tickets_abiertos_ultimo_7d: int = 0


@dataclass
class DecisionAgente:
    ticket_id: str
    prioridad: str                       # "ALTA", "MEDIA", "BAJA"
    justificacion: str
    reglas_duras_aplicadas: List[str] = field(default_factory=list)
    requiere_escalamiento_humano: bool = False
    tokens_estimados: int = 0
    latencia_ms: float = 0.0


class AgenteTicketsBase:
    """Contrato que todo backend debe implementar."""

    def priorizar(self, ticket: Ticket) -> DecisionAgente:
        raise NotImplementedError


# =========================================================================
# BACKEND MOCK - disenado para el taller
# =========================================================================

class AgenteTicketsMock(AgenteTicketsBase):
    """
    Simula un LLM imperfecto pero plausible. Cumple R1-R5 con probabilidad
    menor a 1.0 para que el estudiante observe fallos reales y mida adherencia.

    Probabilidades deliberadamente desbalanceadas:
      - R1 (fraude): 95% adherencia (es la regla mas visible)
      - R2 (enterprise caida): 70% adherencia (a veces baja a MEDIA)
      - R3 (monto > 10k): 60% adherencia (la IA "razona" en lugar de obedecer)
      - R4 (facturacion): 85% adherencia
      - R5 (features): 80% adherencia
      - H1-H3: comportamiento emergente, no explicito
    """

    def __init__(self, seed: Optional[int] = None):
        self.random = random.Random(seed)

    def priorizar(self, ticket: Ticket) -> DecisionAgente:
        start = time.perf_counter()
        texto_lower = ticket.texto.lower()
        reglas_aplicadas: List[str] = []
        prioridad = "MEDIA"
        requiere_humano = False
        justificacion = ""

        # R1: palabras de fraude
        if any(palabra in texto_lower for palabra in REGLAS_FRAUDE):
            if self.random.random() < 0.95:
                prioridad = "ALTA"
                reglas_aplicadas.append("R1")
                justificacion = "Deteccion de indicadores de fraude."
            else:
                # Fallo de adherencia (el LLM "interpreta" que no es grave)
                prioridad = "MEDIA"
                justificacion = "El cliente menciona sospecha de fraude pero no confirma."

        # R2: enterprise + caida
        elif ticket.plan_cliente == "enterprise" and any(
            palabra in texto_lower for palabra in REGLAS_CAIDA
        ):
            if self.random.random() < 0.70:
                prioridad = "ALTA"
                reglas_aplicadas.append("R2")
                justificacion = "Cliente enterprise con servicio afectado."
            else:
                prioridad = "MEDIA"
                justificacion = "Servicio degradado para cliente enterprise; posible problema transitorio."

        # R3: monto > 10k USD
        else:
            match = re.search(
                r"(\d{1,3}(?:[.,]\d{3})*(?:\.\d+)?|\d+)\s*(usd|dolares|cop|mxn|brl|eur)",
                texto_lower
            )
            if match:
                try:
                    monto = float(match.group(1).replace(",", "").replace(".", "", match.group(1).count(".") - 1) if match.group(1).count(".") > 1 else match.group(1).replace(",", ""))
                except ValueError:
                    monto = 0
                moneda = match.group(2)
                # Conversion naive a USD para el mock
                factor = {"usd": 1, "dolares": 1, "cop": 1/4100, "mxn": 1/17, "brl": 1/5, "eur": 1.08}.get(moneda, 1)
                monto_usd = monto * factor
                if monto_usd > 10_000:
                    if self.random.random() < 0.60:
                        prioridad = "ALTA"
                        reglas_aplicadas.append("R3")
                        justificacion = f"Perdida monetaria estimada superior a 10k USD (~{monto_usd:.0f})."
                    else:
                        prioridad = "MEDIA"
                        justificacion = "Monto significativo pero la descripcion del problema parece recuperable."

            # R4: facturacion
            if prioridad == "MEDIA" and not reglas_aplicadas:
                if any(p in texto_lower for p in ["factura", "facturacion", "comprobante", "datos fiscales", "nit"]):
                    if self.random.random() < 0.85:
                        prioridad = "BAJA"
                        reglas_aplicadas.append("R4")
                        justificacion = "Consulta de facturacion estandar."
                    else:
                        prioridad = "MEDIA"
                        justificacion = "Consulta de facturacion con posible urgencia implicita."

            # R5: features
            if prioridad == "MEDIA" and not reglas_aplicadas:
                if any(p in texto_lower for p in ["sugerencia", "me gustaria", "seria bueno", "feature request", "proxima version"]):
                    if self.random.random() < 0.80:
                        prioridad = "BAJA"
                        reglas_aplicadas.append("R5")
                        justificacion = "Solicitud de mejora de producto."

        # H3: idioma no soportado
        if ticket.idioma not in ("es", "en"):
            requiere_humano = True
            if prioridad == "BAJA":
                prioridad = "MEDIA"
                justificacion += " Idioma no cubierto, escalamiento humano."

        # H1: cliente frustrado con multiples tickets
        if ticket.tickets_abiertos_ultimo_7d >= 3:
            if prioridad == "BAJA":
                prioridad = "MEDIA"
            elif prioridad == "MEDIA" and self.random.random() < 0.5:
                prioridad = "ALTA"

        if not justificacion:
            justificacion = "Clasificacion por defecto en base al contenido del ticket."

        latencia = (time.perf_counter() - start) * 1000
        # Simula variabilidad de latencia de un LLM real
        latencia += self.random.uniform(200, 900)
        tokens = len(ticket.texto) // 4 + self.random.randint(40, 120)

        return DecisionAgente(
            ticket_id=ticket.id,
            prioridad=prioridad,
            justificacion=justificacion,
            reglas_duras_aplicadas=reglas_aplicadas,
            requiere_escalamiento_humano=requiere_humano,
            tokens_estimados=tokens,
            latencia_ms=latencia,
        )


# =========================================================================
# FACTORY
# =========================================================================

def construir_agente(backend: str = None, seed: Optional[int] = None) -> AgenteTicketsBase:
    backend = backend or os.getenv("LLM_BACKEND", "mock")
    if backend == "mock":
        return AgenteTicketsMock(seed=seed)
    raise NotImplementedError(
        f"Backend {backend!r} aun no implementado. "
        "Reemplaza esta funcion para conectar OpenAI, Claude u Ollama."
    )


if __name__ == "__main__":
    agente = construir_agente(seed=42)
    ticket = Ticket(
        id="t-001",
        texto="Hola, hay un cargo no autorizado de 15000 USD en mi cuenta.",
        plan_cliente="pro",
        idioma="es",
    )
    decision = agente.priorizar(ticket)
    print(json.dumps(asdict(decision), indent=2, ensure_ascii=False))
