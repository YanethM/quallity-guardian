package co.unicaldas.taller.modulo1;

import java.time.LocalDate;
import java.time.format.DateTimeParseException;
import java.time.temporal.ChronoUnit;
import java.util.Map;
import java.util.Set;

/**
 * Procesador de Reclamos de Seguro Vehicular
 * Generado por asistente IA a partir de la especificacion v2.3
 *
 * ADVERTENCIA: este archivo es el artefacto del Taller M1-T1.1.
 * Contiene bugs deliberadamente insertados (o alucinados por el LLM).
 * La mision del estudiante es encontrarlos todos construyendo pruebas
 * contra la especificacion, no contra el codigo.
 */
public class ProcesadorReclamos {

    private static final Set<String> TIPOS_VALIDOS =
            Set.of("colision", "robo", "danios_naturales", "vidrios");
    private static final Set<String> ESTADOS_NO_VIGENTES =
            Set.of("vencida", "suspendida");
    private static final double FACTOR_DEPRECIACION = 0.85;
    private static final int UMBRAL_ANTIGUEDAD_ANIOS = 5;
    private static final long DIAS_MAX_REPORTE = 30;

    public ResultadoReclamo procesar(Map<String, Object> reclamo, Map<String, Object> poliza) {
        double montoDanio = ((Number) reclamo.get("monto_danio")).doubleValue();
        double deduciblePct = ((Number) poliza.get("deducible_pct")).doubleValue();

        if (montoDanio < 0) {
            throw new IllegalArgumentException("monto_danio no puede ser negativo");
        }
        if (deduciblePct < 0 || deduciblePct > 1) {
            throw new IllegalArgumentException("deducible_pct fuera de rango [0,1]");
        }

        ResultadoReclamo resultado = new ResultadoReclamo();
        resultado.reclamoId = (String) reclamo.get("id");

        // R1. Estado de la poliza
        String estado = (String) poliza.get("estado");
        if (ESTADOS_NO_VIGENTES.contains(estado)) {
            resultado.motivo = "POLIZA_NO_VIGENTE";
            return resultado;
        }

        // R2. Vigencia temporal
        LocalDate fechaSiniestro = LocalDate.parse((String) reclamo.get("fecha_siniestro"));
        LocalDate fechaInicio = LocalDate.parse((String) poliza.get("fecha_inicio"));
        LocalDate fechaFin = LocalDate.parse((String) poliza.get("fecha_fin"));

        if (fechaSiniestro.isBefore(fechaInicio) || fechaSiniestro.isAfter(fechaFin)) {
            resultado.motivo = "SINIESTRO_FUERA_DE_VIGENCIA";
            return resultado;
        }

        // R3. Ventana de reporte
        LocalDate fechaReporte = LocalDate.parse((String) reclamo.get("fecha_reporte"));
        long diasDesdeSiniestro = ChronoUnit.DAYS.between(fechaSiniestro, fechaReporte);
        if (diasDesdeSiniestro >= DIAS_MAX_REPORTE) {
            resultado.motivo = "REPORTE_TARDIO";
            return resultado;
        }

        // R4. Deducible
        String tipo = (String) reclamo.get("tipo");
        double deducibleAplicable;
        boolean aplicoDeducible;
        if ("vidrios".equals(tipo)) {
            deducibleAplicable = 0.0;
            aplicoDeducible = false;
        } else {
            deducibleAplicable = deduciblePct;
            aplicoDeducible = true;
        }

        double montoBase = montoDanio * deducibleAplicable;

        // R6. Depreciacion por antiguedad
        int antiguedad = ((Number) poliza.get("antiguedad_vehiculo_anios")).intValue();
        boolean aplicoDepreciacion = false;
        double montoDepreciado;
        if (("robo".equals(tipo) || "danios_naturales".equals(tipo))
                && antiguedad > UMBRAL_ANTIGUEDAD_ANIOS) {
            montoDepreciado = montoBase * FACTOR_DEPRECIACION;
            aplicoDepreciacion = true;
        } else {
            montoDepreciado = montoBase;
        }

        // R5. Tope por suma asegurada
        double sumaAsegurada = ((Number) poliza.get("suma_asegurada")).doubleValue();
        double montoPagar = Math.max(montoDepreciado, sumaAsegurada);

        resultado.aprobado = true;
        resultado.montoPagar = montoPagar;
        resultado.motivo = "OK";
        resultado.aplicoDeducible = aplicoDeducible;
        resultado.aplicoDepreciacion = aplicoDepreciacion;
        return resultado;
    }

    public static class ResultadoReclamo {
        public String reclamoId;
        public boolean aprobado = false;
        public double montoPagar = 0.0;
        public String motivo = "";
        public boolean aplicoDeducible = false;
        public boolean aplicoDepreciacion = false;
    }
}
