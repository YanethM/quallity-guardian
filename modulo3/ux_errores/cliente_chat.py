"""
Cliente CLI con UX deliberadamente mala para estudiar errores.

Los 5 modos de fallo producen mensajes terribles. La mision del estudiante
es proponer una version mejorada.

Ejecutar:  python cliente_chat.py
Variar:    MODO_FALLO=timeout python cliente_chat.py
           MODO_FALLO=api_caida python cliente_chat.py
           etc.
"""

import json
from servicio_ia import ServicioIAMock


def main():
    servicio = ServicioIAMock()
    print("=== Cliente de Resumenes ===")
    documento = (
        "Documento de prueba con contenido representativo sobre calidad "
        "de software en sistemas con IA generativa."
    )
    print(f"Enviando documento de {len(documento)} caracteres...\n")

    try:
        respuesta = servicio.resumir(documento)
    except ConnectionError as e:
        # UX MALA: muestra el stack trace al usuario
        print(f"Error: {e}")
        return

    if not respuesta.exitosa:
        # UX MALA: mensaje tecnico e inaccionable
        if respuesta.tipo_fallo == "timeout":
            print("Error 504")
        elif respuesta.tipo_fallo == "json_corrupto":
            # UX MALA: intenta parsear y falla
            try:
                json.loads(respuesta.json_crudo)
            except json.JSONDecodeError as e:
                print(f"Error de parsing: {e}")
            return
        elif respuesta.tipo_fallo == "parcial":
            # UX MALA: muestra la respuesta truncada como si fuera completa
            print(f"Resumen: {respuesta.texto}")
        return

    # Caso exitoso
    if respuesta.tipo_fallo == "costo_alto":
        # UX MALA: no informa del costo inusual, solo imprime el texto largo
        print(f"Resumen: {respuesta.texto[:200]}...")
    else:
        print(f"Resumen: {respuesta.texto}")


if __name__ == "__main__":
    main()
