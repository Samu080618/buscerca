package co.buscerca.app.datos

// Objetos que viajan entre la app y la API REST (los nombres coinciden con el JSON del servidor).

data class Credenciales(val correo: String, val contrasena: String)
data class UsuarioSesion(val id: Int, val nombre: String, val rol: String)
data class RespuestaLogin(val token: String, val usuario: UsuarioSesion)

// ---------- Módulo 02: Panel del Conductor ----------
data class RutaItem(val id_ruta: Int, val codigo: String, val nombre: String, val origen: String, val destino: String) {
    override fun toString() = "$codigo $nombre"
}
data class VehiculoItem(val id_vehiculo: Int, val placa: String, val numero_interno: String, val tipo: String) {
    override fun toString() = "$numero_interno · $placa · $tipo"
}
data class Opciones(val rutas: List<RutaItem>, val vehiculos: List<VehiculoItem>)
data class NuevoRecorrido(val id_ruta: Int?, val id_vehiculo: Int?)
data class RutaCorta(val id: Int, val codigo: String, val nombre: String)
data class VehiculoCorto(val id: Int, val placa: String, val numero_interno: String)
data class RecorridoInfo(
    val id_recorrido: Int, val estado: String, val ruta: RutaCorta, val vehiculo: VehiculoCorto,
    val fecha_inicio: String, val fecha_fin: String?, val velocidad_promedio: Double? = null,
    val ubicaciones_registradas: Int? = null, val duracion_minutos: Int? = null,
)
data class Coordenada(val latitud: Double, val longitud: Double, val velocidad: Double?, val fecha_hora: String)
data class Lote(val coordenadas: List<Coordenada>)
data class ResultadoLote(val recibidas: Int, val guardadas: Int, val duplicadas: Int, val velocidad_promedio: Double?)
data class TipoNovedad(val id_tipo_novedad: Int, val descripcion: String) { override fun toString() = descripcion }
data class NuevaNovedad(val id_tipo_novedad: Int?, val comentario: String?, val latitud: Double?, val longitud: Double?)
data class NovedadRegistrada(val id_novedad: Int, val mensaje: String)

// ---------- Módulo 03: Panel del Pasajero ----------
data class Eta(val estado: String, val minutos: Double?, val aproximado: Boolean, val texto: String)
data class Bus(
    val id_recorrido: Int, val numero_interno: String, val placa: String, val latitud: Double, val longitud: Double,
    val senal: String, val etiqueta: String?, val eta: Eta?,
)
data class Abordaje(val id_paradero: Int, val nombre: String, val metros: Int)
data class DestinoParadero(val id_paradero: Int, val nombre: String)
data class ProximoBus(val numero_interno: String, val eta: Eta, val indicador: String)
data class ResultadoRuta(
    val id_ruta: Int, val codigo: String, val nombre: String, val sentido: String, val abordaje: Abordaje,
    val destino: DestinoParadero, val vehiculos_operando: Int, val proximo_bus: ProximoBus?, val proxima_salida: String?,
)
data class Busqueda(val texto: String, val resultados: List<ResultadoRuta>, val mensaje: String?)
data class ParaderoRuta(val id_paradero: Int, val nombre: String, val latitud: Double, val longitud: Double, val orden: Int)
data class Trazado(
    val id_ruta: Int, val codigo: String, val nombre: String, val estado: String,
    val trazado: List<List<Double>>, val paraderos: List<ParaderoRuta>, val refresco_segundos: Int,
)
data class BusesRuta(val id_ruta: Int, val buses: List<Bus>, val mensaje: String?, val proxima_salida: String?, val refresco_segundos: Int)
data class Conductor(val nombre: String, val foto_url: String?)
data class Ficha(
    val id_recorrido: Int, val numero_interno: String, val placa: String, val tipo: String, val empresa: String,
    val conductor: Conductor, val hora_salida: String, val estado: String,
)
data class ParaderoInfo(val id_paradero: Int, val nombre: String, val municipio: String)
data class Llegadas(val paradero: ParaderoInfo, val llegadas: List<Bus>, val mensaje: String?, val proxima_salida: String?)
data class Favorito(
    val id_favorito: Int, val tipo: String, val id_ruta: Int?, val id_paradero: Int?, val alias: String?,
    val ruta_codigo: String?, val ruta_nombre: String?, val paradero_nombre: String?, val disponible: Boolean, val aviso: String?,
) {
    val titulo get() = alias ?: listOfNotNull(ruta_codigo, paradero_nombre).joinToString(" · ")
}
data class NuevoFavorito(val tipo: String, val id_ruta: Int?, val id_paradero: Int?, val alias: String?)
data class Renombrar(val alias: String?)

// ---------- Módulo 01: Autenticación y Perfiles ----------
data class Registro(val nombre: String, val correo: String, val contrasena: String, val rol: String, val telefono: String?)
data class Mensaje(val mensaje: String, val codigo_demo: String? = null)
data class CorreoReq(val correo: String)
data class Restablecer(val correo: String, val codigo: String, val nueva: String)
data class Perfil(
    val id_usuario: Int, val nombre: String, val correo: String, val rol: String,
    val telefono: String?, val direccion: String?, val mensaje: String? = null,
)
data class DatosPerfil(val nombre: String, val telefono: String?, val direccion: String?)
data class CambioClave(val actual: String, val nueva: String)

// ---------- Módulo 04: Reporte comunitario ----------
data class OpcionesComunidad(val estados_bus: List<String>, val tipos_alerta: List<String>)
data class Posicion(val latitud: Double?, val longitud: Double?)
data class AbordajeConfirmado(val id_reporte: Int, val mensaje: String, val distancia_m: Int, val confirmaciones: Int)
data class EstadoBus(val estado: String?, val comentario: String?, val foto_base64: String?)
data class NuevaAlerta(val tipo: String?, val comentario: String?, val latitud: Double?, val longitud: Double?)
data class ReporteCreado(val id_reporte: Int, val mensaje: String)
data class Reporte(
    val id_reporte: Int?, val origen: String, val tipo: String, val categoria: String?, val comentario: String?, val bus: String?,
    val hora: String, val hace: String, val tiene_foto: Boolean, val votos_si: Int, val votos_no: Int, val precision: Int?,
    val propio: Boolean, val mi_voto: Boolean?,
)
data class AbordajesBus(val bus: String, val pasajeros: Int, val ultima: String)
data class ReportesRuta(val id_ruta: Int, val ruta: String, val reportes: List<Reporte>, val abordajes: List<AbordajesBus>, val mensaje: String?)
data class Voto(val precisa: Boolean?)
data class ResultadoVoto(val id_reporte: Int, val votos_si: Int, val votos_no: Int, val precision: Int, val oculto: Boolean, val mensaje: String)

// ---------- Módulo 05: Gestión administrativa de rutas ----------
data class RutaAdmin(
    val id_ruta: Int, val codigo: String, val nombre: String, val origen: String, val destino: String, val tarifa: Int,
    val velocidad_historica_kmh: Double, val estado: String, val paraderos: Int, val recorridos: Int, val en_curso: Int,
    val lista_paraderos: List<ParaderoAdmin>? = null, val mensaje: String? = null,
) { override fun toString() = "$codigo $nombre" }
data class ParaderoAdmin(val id_paradero: Int, val nombre: String, val latitud: Double, val longitud: Double, val orden: Int, val km_desde_inicio: Double)
data class NuevaRuta(val codigo: String?, val nombre: String?, val origen: String?, val destino: String?, val tarifa: Int?, val velocidad_historica_kmh: Double?)
data class CambiosRuta(val nombre: String? = null, val origen: String? = null, val destino: String? = null, val tarifa: Int? = null,
                       val velocidad_historica_kmh: Double? = null, val estado: String? = null)
data class RutaEliminada(val id_ruta: Int, val eliminada: Boolean, val estado: String?, val mensaje: String)
data class NuevoParadero(val nombre: String?, val vereda: String?, val municipio: String?, val latitud: Double?, val longitud: Double?, val orden: Int?)
data class ParaderoRegistrado(val id_paradero: Int, val orden: Int, val ruta: RutaAdmin, val mensaje: String)
data class ConductorAdmin(val id_usuario: Int, val nombre: String, val correo: String, val vehiculo_asignado: String?) {
    override fun toString() = nombre + (vehiculo_asignado?.let { " (tiene el $it)" } ?: "")
}
data class VehiculoAdmin(val id_vehiculo: Int, val placa: String, val numero_interno: String, val tipo: String, val empresa: String,
                         val conductor_asignado: String?, val en_curso: Boolean) {
    override fun toString() = "$numero_interno · $placa" + (conductor_asignado?.let { " ($it)" } ?: " (libre)")
}
data class Asignacion(val id_asignacion: Int, val id_conductor: Int, val conductor: String, val id_vehiculo: Int, val numero_interno: String,
                      val placa: String, val tipo: String, val fecha_inicio: String)
data class DatosAsignacion(val conductores: List<ConductorAdmin>, val vehiculos: List<VehiculoAdmin>, val asignaciones: List<Asignacion>)
data class NuevaAsignacion(val id_conductor: Int?, val id_vehiculo: Int?)
data class AsignacionHecha(val id_asignacion: Int, val conductor: String, val vehiculo: String, val mensaje: String)
data class RecorridoHistorial(
    val id_recorrido: Int, val ruta_codigo: String, val ruta_nombre: String, val numero_interno: String, val placa: String, val conductor: String,
    val estado: String, val fecha_inicio: String, val fecha_fin: String?, val duracion_min: Int, val ubicaciones: Int,
    val velocidad_promedio: Double?, val novedades: Int,
)
data class Historial(val desde: String, val hasta: String, val total: Int, val horas_totales: Double, val recorridos: List<RecorridoHistorial>, val mensaje: String?)
