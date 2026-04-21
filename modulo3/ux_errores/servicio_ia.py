"""
Servicio IA mock - 5 modos de fallo para estudiar UX de error.

El servicio simula un asistente de resumen de documentos.
Cada llamada puede fallar de una forma distinta controlada por env var
MODO_FALLO.

Modos:
  ok            -> responde correctamente
  timeout       -> tarda 60 segundos y luego responde
  api_caida     -> levanta ConnectionError
  json_corrupto -> retorna JSON malformado
  parcial       -> retorna respuesta truncada a mitad de frase
  costo_alto    -> consume 10x los tokens esperados

Ejecutar cliente:  python cliente_chat.py
"""

import os
import json
import random
import time
from dataclasses import dataclass
from typing import Optional


@dataclass
class RespuestaIA:
    texto: Optional[str]
    json_crudo: Optional[str]
    tokens_usados: int
    latencia_ms: float
    exitosa: bool
    tipo_fallo: Optional[str] = None


class ServicioIAMock:
    def __init__(self, modo: Optional[str] = None, seed: int = 42):
        self.modo = modo or os.getenv("MODO_FALLO", "aleatorio")
        self.random = random.Random(seed)

    def _elegir_modo(self) -> str:
        if self.modo != "aleatorio":
            return self.modo
        modos = ["ok"] * 4 + ["timeout", "api_caida", "json_corrupto", "parcial", "costo_alto"]
        return self.random.choice(modos)

    def resumir(self, documento: str) -> RespuestaIA:
        modo = self._elegir_modo()
        inicio = time.perf_counter()

        if modo == "api_caida":
            raise ConnectionError("connection refused: upstream LLM provider unreachable")

        if modo == "timeout":
            # En el taller simulamos con 3 segundos para no bloquear la clase.
            # En produccion real seria un timeout verdadero de 30-60 s.
            time.sleep(3)
            latencia = (time.perf_counter() - inicio) * 1000
            return RespuestaIA(
                texto=None,
                json_crudo=None,
                tokens_usados=0,
                latencia_ms=latencia,
                exitosa=False,
                tipo_fallo="timeout",
            )

        if modo == "json_corrupto":
            crudo = '{"resumen": "Este documento trata sobre', 
            return RespuestaIA(
                texto=None,
                json_crudo=crudo,
                tokens_usados=80,
                latencia_ms=(time.perf_counter() - inicio) * 1000,
                exitosa=False,
                tipo_fallo="json_corrupto",
            )

        if modo == "parcial":
            texto = (
                "Este documento analiza los procesos de calidad en sistemas con IA. "
                "Los autores identifican tres desafios principales: el primero es"
            )
            return RespuestaIA(
                texto=texto,
                json_crudo=json.dumps({"resumen": texto}),
                tokens_usados=60,
                latencia_ms=(time.perf_counter() - inicio) * 1000,
                exitosa=False,
                tipo_fallo="parcial",
            )

        if modo == "costo_alto":
            texto = "Este documento analiza... " * 200
            return RespuestaIA(
                texto=texto,
                json_crudo=json.dumps({"resumen": texto}),
                tokens_usados=4500,
                latencia_ms=(time.perf_counter() - inicio) * 1000,
                exitosa=True,
                tipo_fallo="costo_alto",
            )

        # OK
        texto = (
            "Este documento analiza los procesos de calidad en sistemas con IA y "
            "presenta tres recomendaciones principales aplicables a entornos empresariales."
        )
        return RespuestaIA(
            texto=texto,
            json_crudo=json.dumps({"resumen": texto}),
            tokens_usados=180,
            latencia_ms=(time.perf_counter() - inicio) * 1000,
            exitosa=True,
        )
