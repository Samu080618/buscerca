package co.buscerca.app.dominio

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.LocalDate

/** Pruebas de las reglas de la app para el Módulo 04 (reporte comunitario) y el Módulo 05 (administración de rutas). */
class ModulosCuatroCincoTest {
    @Test fun estadoObligatorioYFotoMaxima() {
        assertEquals("Elige el estado del bus", ValidadorReporte.estado(null))
        assertNull(ValidadorReporte.estado("Lleno de pie"))
        assertEquals("La foto supera 1 MB", ValidadorReporte.foto(1024 * 1024 + 1))
        assertNull(ValidadorReporte.foto(200_000))
    }

    @Test fun alertaOtroExigeComentario() {
        assertEquals("Elige el tipo de alerta", ValidadorReporte.alerta(null, ""))
        assertEquals("Describe la novedad en el comentario", ValidadorReporte.alerta("Otro", " "))
        assertEquals("El comentario admite máximo 200 caracteres", ValidadorReporte.alerta("Demora", "x".repeat(201)))
        assertNull(ValidadorReporte.alerta("Vía bloqueada", ""))
    }

    @Test fun textoDePrecision() {
        assertEquals("Sin calificaciones", ValidadorReporte.precision(0, 0))
        assertEquals("67 % lo considera preciso (3 votos)", ValidadorReporte.precision(2, 1))
    }

    @Test fun codigoYDatosDeRuta() {
        assertNull(ValidadorRuta.ruta("R-13", "Cogua – Rincón Santo", "Cogua", "Rincón Santo", 3200, 24.0))
        assertEquals("El código debe tener el formato R-NN, por ejemplo R-13", ValidadorRuta.ruta("Ruta13", "Cogua – Rincón Santo", "Cogua", "Rincón Santo", 3200, 24.0))
        assertEquals("El origen y el destino deben ser diferentes", ValidadorRuta.ruta("R-13", "Cogua – Cogua", "Cogua", "cogüa".replace("ü", "u"), 3200, 24.0))
        assertEquals("La tarifa debe estar entre 0 y 20.000 pesos", ValidadorRuta.ruta(null, "Cogua – Rincón Santo", "Cogua", "Rincón Santo", 25000, 24.0))
    }

    @Test fun paraderoDentroDelAreaDeServicio() {
        assertTrue(ValidadorRuta.enZona(5.0605, -73.9785))
        assertFalse(ValidadorRuta.enZona(6.25, -75.56))
        assertEquals("Marca el paradero en el mapa", ValidadorRuta.paradero("Parque", "Cogua", null, null))
        assertEquals("El punto está fuera del área de servicio", ValidadorRuta.paradero("Parque", "Cogua", 6.25, -75.56))
    }

    @Test fun rangoDelHistorial() {
        assertNull(ValidadorRuta.rangoHistorial(LocalDate.of(2026, 12, 10), LocalDate.of(2026, 12, 17)))
        assertEquals("Consulta máximo 31 días", ValidadorRuta.rangoHistorial(LocalDate.of(2026, 10, 1), LocalDate.of(2026, 12, 17)))
        assertEquals("La fecha inicial no puede ser posterior a la final", ValidadorRuta.rangoHistorial(LocalDate.of(2026, 12, 17), LocalDate.of(2026, 12, 1)))
    }
}
