package co.buscerca.app.presentacion.admin

import android.os.Bundle
import android.text.InputType
import android.widget.CheckBox
import co.buscerca.app.datos.CambiosRuta
import co.buscerca.app.datos.NuevaRuta
import co.buscerca.app.datos.RutaAdmin
import co.buscerca.app.dominio.ValidadorRuta
import co.buscerca.app.presentacion.*

/** CU-501 Crear ruta (HU-0501) y CU-504 Modificar o eliminar ruta (HU-0504). */
class UIEditarRuta : PantallaBase() {
    private var ruta: RutaAdmin? = null

    override fun onCreate(estado: Bundle?) {
        super.onCreate(estado)
        val idRuta = intent.getIntExtra("ruta", 0)
        val nueva = idRuta == 0
        val p = Pantalla(this, if (nueva) "Nueva ruta" else "Editar ruta", if (nueva) "Queda inactiva hasta registrar 2 paraderos" else null)
        val c = p.contenido
        val codigo = campo("Código (R-NN)").apply { isEnabled = nueva }
        val nombre = campo("Nombre, ej.: Cogua – Rincón Santo")
        val origen = campo("Origen"); val destino = campo("Destino")
        val tarifa = campo("Tarifa en pesos", InputType.TYPE_CLASS_NUMBER)
        val velocidad = campo("Velocidad histórica (km/h)", InputType.TYPE_CLASS_NUMBER or InputType.TYPE_NUMBER_FLAG_DECIMAL).apply { setText("25") }
        val activa = CheckBox(this).apply { text = "Ruta activa (visible para los pasajeros)"; textSize = 16f; isEnabled = !nueva }
        listOf("Código" to codigo, "Nombre" to nombre, "Origen" to origen, "Destino" to destino, "Tarifa" to tarifa, "Velocidad histórica" to velocidad).forEach { (t, v) ->
            c.agregar(texto(t, 14f, Colores.GRIS, true), 12); c.agregar(v, 4)
        }
        c.agregar(activa, 12)
        val error = texto("", 14f, Colores.ROJO); c.agregar(error, 8)
        c.agregar(boton("Guardar") {
            error.text = ""
            val t = tarifa.text.toString().toIntOrNull(); val v = velocidad.text.toString().toDoubleOrNull()
            ValidadorRuta.ruta(if (nueva) codigo.text.toString() else null, nombre.text.toString(), origen.text.toString(), destino.text.toString(), t, v)
                ?.let { error.text = it; return@boton }
            tarea({ _, m -> error.text = m }) {
                val r = if (nueva) api.crearRuta(NuevaRuta(codigo.text.toString().trim().uppercase(), nombre.text.toString(), origen.text.toString(), destino.text.toString(), t, v))
                else api.modificarRuta(idRuta, CambiosRuta(nombre.text.toString(), origen.text.toString(), destino.text.toString(), t, v,
                    if (activa.isChecked) "Activa" else "Inactiva"))
                aviso(r.mensaje ?: "Cambios guardados")
                if (nueva) irA(UIParaderosMapa::class.java) { putExtra("ruta", r.id_ruta) }
                finish()
            }
        }, 8)
        if (!nueva) {
            c.agregar(botonBorde("📍 Paraderos en el mapa") { irA(UIParaderosMapa::class.java) { putExtra("ruta", idRuta) } }, 8)   // HU-0503
            c.agregar(botonBorde("Eliminar ruta", Colores.ROJO) {
                confirmar("Eliminar ruta", "Si la ruta tiene recorridos en el historial se inactivará en lugar de borrarse. ¿Continuar?", "Eliminar") {
                    tarea({ _, m -> error.text = m }) { aviso(api.eliminarRuta(idRuta).mensaje); finish() }
                }
            }, 8)
            tarea {
                val r = api.rutaAdmin(idRuta); ruta = r
                codigo.setText(r.codigo); nombre.setText(r.nombre); origen.setText(r.origen); destino.setText(r.destino)
                tarifa.setText(r.tarifa.toString()); velocidad.setText(r.velocidad_historica_kmh.toString()); activa.isChecked = r.estado == "Activa"
                p.subtitulo("${r.paraderos} paraderos · ${r.recorridos} recorridos")
            }
        }
        pestanasAdmin(p, "")
    }
}
