package co.buscerca.app.dominio

/**
 * Reglas de la app que no dependen de Android, para poder probarlas con JUnit en el computador.
 * Los mensajes son los mismos de los criterios de aceptación.
 */
object Mensajes {
    const val SIN_PERMISO = "No se puede iniciar el recorrido sin el permiso de ubicación"
    const val SIN_CONEXION = "No fue posible conectar con el servidor"
    const val NOVEDAD_SIN_CONEXION = "No fue posible enviar el reporte"
    const val NOVEDAD_OK = "Novedad reportada"
    const val TIPO_OBLIGATORIO = "Selecciona el tipo de novedad"
    const val MIN_LETRAS = "Escribe al menos 3 letras"
    const val RASTREO_DETENIDO = "El rastreo se detuvo: activa la ubicación"
    const val RECORRIDO_TERMINADO = "Este recorrido ya terminó"
}

/** HU-0201: el botón Iniciar recorrido solo se habilita con ruta y vehículo (CP-0201-01, CP-0201-03). */
object ReglasRecorrido {
    fun puedeIniciar(idRuta: Int?, idVehiculo: Int?) = idRuta != null && idVehiculo != null

    /** Devuelve el mensaje que impide iniciar o null si se puede llamar a la API. */
    fun validarInicio(idRuta: Int?, idVehiculo: Int?, permisoUbicacion: Boolean): String? = when {
        !puedeIniciar(idRuta, idVehiculo) -> "Selecciona la ruta y el vehículo"
        !permisoUbicacion -> Mensajes.SIN_PERMISO
        else -> null
    }

    const val INTERVALO_MS = 10_000L   // RN-202: una ubicación cada 10 segundos
}

/** HU-0204: validaciones del formulario de novedad (CP-0204-02 y CP-0204-03). */
object ValidadorNovedad {
    const val MAX_COMENTARIO = 200

    fun validar(idTipo: Int?, comentario: String): String? = when {
        idTipo == null -> Mensajes.TIPO_OBLIGATORIO
        comentario.length > MAX_COMENTARIO -> "El comentario admite máximo 200 caracteres"
        else -> null
    }

    /** El campo de texto no deja escribir más de 200 caracteres. */
    fun recortar(texto: String) = texto.take(MAX_COMENTARIO)
}

/** HU-0301: validación del texto antes de enviar la búsqueda (RN-301, CP-0301-02). */
object ValidadorBusqueda {
    fun letrasEfectivas(texto: String) = texto.count { it.isLetter() }
    fun validar(texto: String): String? = if (letrasEfectivas(texto) < 3) Mensajes.MIN_LETRAS else null
}

/** HU-0305: alias de favoritos (RN-310, CP-0305-04). */
object ValidadorFavorito {
    const val MAX_ALIAS = 30
    fun validarAlias(alias: String): String? = if (alias.trim().length > MAX_ALIAS) "El alias admite máximo 30 caracteres" else null
}

/** Formato de la velocidad que ve el conductor (CP-0203-04). */
fun formatoVelocidad(kmh: Double?): String = if (kmh == null) "— km/h" else "${Math.round(kmh)} km/h"

/** Módulo 01: validaciones de registro, recuperación y perfil (las mismas reglas que la API). */
object ValidadorCuenta {
    private val CORREO = Regex("^[^@\\s]+@[^@\\s]+\\.[A-Za-z]{2,}$")
    const val CLAVE_DEBIL = "La contraseña debe tener mínimo 8 caracteres, con letras y números"

    fun correo(c: String): String? = if (CORREO.matches(c.trim())) null else "Escribe un correo válido"
    fun contrasena(c: String): String? = if (c.length >= 8 && c.any { it.isLetter() } && c.any { it.isDigit() }) null else CLAVE_DEBIL
    fun nombre(n: String): String? = if (n.trim().length in 3..80) null else "Escribe tu nombre completo (entre 3 y 80 caracteres)"
    fun telefono(t: String): String? = if (t.isBlank() || Regex("\\d{7,10}").matches(t.trim())) null else "El teléfono debe tener entre 7 y 10 dígitos"
    fun coinciden(a: String, b: String): String? = if (a == b) null else "Las contraseñas no coinciden"

    fun registro(nombre: String, correo: String, clave: String, confirmacion: String, telefono: String) =
        nombre(nombre) ?: correo(correo) ?: contrasena(clave) ?: coinciden(clave, confirmacion) ?: telefono(telefono)
}

/** Módulo 04: validaciones del reporte comunitario antes de llamar a la API (RN-402 y RN-403). */
object ValidadorReporte {
    const val MAX_COMENTARIO = 200
    const val MAX_FOTO_BYTES = 1024 * 1024

    fun estado(estado: String?): String? = if (estado.isNullOrBlank()) "Elige el estado del bus" else null
    fun foto(bytes: Int?): String? = if (bytes != null && bytes > MAX_FOTO_BYTES) "La foto supera 1 MB" else null
    fun alerta(tipo: String?, comentario: String): String? = when {
        tipo.isNullOrBlank() -> "Elige el tipo de alerta"
        tipo == "Otro" && comentario.isBlank() -> "Describe la novedad en el comentario"
        comentario.length > MAX_COMENTARIO -> "El comentario admite máximo 200 caracteres"
        else -> null
    }
    /** Texto de precisión que se muestra en cada reporte (RN-405). */
    fun precision(si: Int, no: Int): String = if (si + no == 0) "Sin calificaciones" else "${Math.round(100.0 * si / (si + no))} % lo considera preciso (${si + no} votos)"
}

/** Módulo 05: validaciones de la administración de rutas (RN-501, RN-503 y RN-505). */
object ValidadorRuta {
    private val CODIGO = Regex("^R-\\d{2}$")
    fun codigo(c: String): String? = if (CODIGO.matches(c.trim().uppercase())) null else "El código debe tener el formato R-NN, por ejemplo R-13"
    fun ruta(codigo: String?, nombre: String, origen: String, destino: String, tarifa: Int?, velocidad: Double?): String? = when {
        codigo != null && codigo(codigo) != null -> codigo(codigo)
        nombre.trim().length !in 5..60 -> "El nombre debe tener entre 5 y 60 caracteres"
        origen.trim().length !in 3..60 -> "El origen debe tener entre 3 y 60 caracteres"
        destino.trim().length !in 3..60 -> "El destino debe tener entre 3 y 60 caracteres"
        sinTildes(origen) == sinTildes(destino) -> "El origen y el destino deben ser diferentes"
        tarifa == null || tarifa !in 0..20000 -> "La tarifa debe estar entre 0 y 20.000 pesos"
        velocidad == null || velocidad < 5 || velocidad > 80 -> "La velocidad histórica debe estar entre 5 y 80 km/h"
        else -> null
    }
    fun enZona(lat: Double, lon: Double) = lat in 4.50..5.60 && lon in -74.50..-73.40
    fun paradero(nombre: String, municipio: String, lat: Double?, lon: Double?): String? = when {
        lat == null || lon == null -> "Marca el paradero en el mapa"
        !enZona(lat, lon) -> "El punto está fuera del área de servicio"
        nombre.trim().length !in 3..80 -> "El nombre del paradero debe tener entre 3 y 80 caracteres"
        municipio.trim().length !in 3..60 -> "El municipio debe tener entre 3 y 60 caracteres"
        else -> null
    }
    fun rangoHistorial(desde: java.time.LocalDate, hasta: java.time.LocalDate): String? = when {
        desde.isAfter(hasta) -> "La fecha inicial no puede ser posterior a la final"
        java.time.temporal.ChronoUnit.DAYS.between(desde, hasta) + 1 > 31 -> "Consulta máximo 31 días"
        else -> null
    }
    private fun sinTildes(s: String) = java.text.Normalizer.normalize(s.trim().lowercase(), java.text.Normalizer.Form.NFD).replace(Regex("\\p{M}"), "")
}
