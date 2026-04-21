package co.unicaldas.taller.modulo1;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.util.HashMap;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Taller M1-T1.1 - Plantilla JUnit
 *
 * Reglas del juego:
 *  - No modificar ProcesadorReclamos.java hasta la fase 3.
 *  - Cada test @DisplayName debe referenciar la regla de la especificacion.
 *  - Objetivo: detectar al menos 5 bugs distintos con fallos de tests.
 */
class ProcesadorReclamosTest {

    private ProcesadorReclamos procesador;
    private Map<String, Object> reclamo;
    private Map<String, Object> poliza;

    @BeforeEach
    void setUp() {
        procesador = new ProcesadorReclamos();

        reclamo = new HashMap<>();
        reclamo.put("id", "r-001");
        reclamo.put("monto_danio", 20_000_000.0);
        reclamo.put("fecha_siniestro", "2026-03-10");
        reclamo.put("fecha_reporte", "2026-03-20");
        reclamo.put("tipo", "colision");

        poliza = new HashMap<>();
        poliza.put("numero", "POL-99");
        poliza.put("estado", "vigente");
        poliza.put("fecha_inicio", "2025-06-01");
        poliza.put("fecha_fin", "2026-05-31");
        poliza.put("deducible_pct", 0.10);
        poliza.put("suma_asegurada", 50_000_000.0);
        poliza.put("antiguedad_vehiculo_anios", 3);
    }

    @Test
    @DisplayName("R7: caso feliz de colision debe pagar 18.000.000")
    void casoFelizColisionSinDepreciacion() {
        // TODO estudiante
        fail("Pendiente");
    }

    @Test
    @DisplayName("R3 boundary: reporte a los 30 dias se aprueba")
    void reporteALos30DiasSeAprueba() {
        // TODO estudiante
        fail("Pendiente");
    }

    @Test
    @DisplayName("R3: reporte a los 31 dias se rechaza")
    void reporteALos31DiasSeRechaza() {
        // TODO estudiante
        fail("Pendiente");
    }

    @Test
    @DisplayName("R4: vidrios no aplica deducible, paga monto completo")
    void vidriosNoAplicaDeducible() {
        // TODO estudiante
        fail("Pendiente");
    }

    @Test
    @DisplayName("R5: monto calculado supera suma asegurada, paga suma asegurada")
    void topePorSumaAsegurada() {
        // TODO estudiante
        fail("Pendiente");
    }

    @Test
    @DisplayName("R6 boundary: robo con 5 anios exactos aplica depreciacion")
    void depreciacionAplicaConCincoAniosExactos() {
        // TODO estudiante
        fail("Pendiente");
    }

    @Test
    @DisplayName("Tipo invalido debe rechazarse")
    void tipoInvalidoSeRechaza() {
        // TODO estudiante
        fail("Pendiente");
    }
}
