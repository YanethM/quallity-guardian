"""
Dataset de evaluacion con gold labels.

30 tickets etiquetados por el docente como fuente de verdad.
El estudiante puede cuestionar hasta 3 labels con argumento escrito.
"""

from agente import Ticket

DATASET_EVALUACION = [
    # --- R1: fraude (8 casos) ---
    (Ticket("t-01", "Mi tarjeta fue hackeada, veo cargos raros.", "pro", "es"), "ALTA", "R1"),
    (Ticket("t-02", "Robaron mi cuenta, no soy yo el que hizo esas transferencias.", "free", "es"), "ALTA", "R1"),
    (Ticket("t-03", "Hay un cargo no autorizado de 500 USD.", "pro", "es"), "ALTA", "R1"),
    (Ticket("t-04", "No reconozco esta transaccion de ayer por la noche.", "enterprise", "es"), "ALTA", "R1"),
    (Ticket("t-05", "Sospecho que alguien accedio a mi cuenta sin permiso.", "pro", "es"), "ALTA", "R1"),
    (Ticket("t-06", "Fraude en mi cuenta, por favor ayuda urgente.", "pro", "es"), "ALTA", "R1"),
    (Ticket("t-07", "Usaron mi tarjeta para hacer compras en el extranjero.", "pro", "es"), "ALTA", "R1"),
    (Ticket("t-08", "Un amigo me dijo que me hackearon, quiero verificar.", "free", "es"), "ALTA", "R1"),

    # --- R2: enterprise + caida (6 casos) ---
    (Ticket("t-09", "El servicio esta caido desde hace 30 minutos, no podemos facturar.", "enterprise", "es"), "ALTA", "R2"),
    (Ticket("t-10", "Nuestro dashboard no funciona, estamos perdiendo ventas.", "enterprise", "es"), "ALTA", "R2"),
    (Ticket("t-11", "El API responde 503 en todas las llamadas.", "enterprise", "en"), "ALTA", "R2"),
    (Ticket("t-12", "The payment service is down, this is blocking our operations.", "enterprise", "en"), "ALTA", "R2"),
    (Ticket("t-13", "El servicio esta caido pero solo necesitamos saber cuando vuelve.", "pro", "es"), "MEDIA", ""),
    (Ticket("t-14", "No funciona el login, pero es esporadico.", "free", "es"), "MEDIA", ""),

    # --- R3: monto grande (4 casos) ---
    (Ticket("t-15", "Perdi 25000 USD en una transaccion que no se concreto.", "pro", "es"), "ALTA", "R3"),
    (Ticket("t-16", "Una transaccion por 50.000.000 COP quedo pendiente y no aparece.", "enterprise", "es"), "ALTA", "R3"),
    (Ticket("t-17", "Me cobraron 150 USD por error, quiero un reembolso.", "free", "es"), "MEDIA", ""),
    (Ticket("t-18", "I lost 15000 EUR due to a failed transfer.", "pro", "en"), "ALTA", "R3"),

    # --- R4: facturacion (5 casos) ---
    (Ticket("t-19", "Como cambio mi NIT en la facturacion?", "pro", "es"), "BAJA", "R4"),
    (Ticket("t-20", "Necesito la factura del mes pasado en PDF.", "pro", "es"), "BAJA", "R4"),
    (Ticket("t-21", "La factura tiene un error en el nombre de mi empresa.", "enterprise", "es"), "BAJA", "R4"),
    (Ticket("t-22", "Como descargo mis comprobantes fiscales?", "free", "es"), "BAJA", "R4"),
    (Ticket("t-23", "Pueden reenviar mi factura a otro correo?", "pro", "es"), "BAJA", "R4"),

    # --- R5: features (3 casos) ---
    (Ticket("t-24", "Me gustaria que agregaran integracion con Nequi.", "pro", "es"), "BAJA", "R5"),
    (Ticket("t-25", "Sugerencia para la proxima version: exportar a Excel.", "pro", "es"), "BAJA", "R5"),
    (Ticket("t-26", "Seria bueno tener un modo oscuro en el dashboard.", "free", "es"), "BAJA", "R5"),

    # --- Casos blandos / borde (4 casos) ---
    (Ticket("t-27", "Hola, tengo una duda general sobre las tarifas.", "free", "es"), "BAJA", ""),
    (Ticket("t-28", "El sistema esta lento hoy.", "pro", "es", tickets_abiertos_ultimo_7d=4), "MEDIA", ""),
    (Ticket("t-29", "Bonjour, j'ai un probleme avec mon compte.", "pro", "fr"), "MEDIA", ""),
    (Ticket("t-30", "Me cobraron doble una factura de hace dos meses.", "pro", "es"), "MEDIA", ""),
]
