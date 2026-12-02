package co.buscerca.app.presentacion.comunidad

import android.app.AlertDialog
import android.graphics.BitmapFactory
import android.os.Bundle
import android.widget.ImageView
import android.widget.LinearLayout
import co.buscerca.app.datos.Reporte
import co.buscerca.app.datos.Voto
import co.buscerca.app.dominio.ValidadorReporte
import co.buscerca.app.presentacion.*
import co.buscerca.app.presentacion.pasajero.pestanasPasajero
import kotlinx.coroutines.Job

/** CU-404 Consultar reportes de la ruta (HU-0404) y CU-405 Calificar reporte (HU-0405). */
class UIReportesRuta : PantallaBase() {
    private lateinit var lista: LinearLayout
    private var idRuta = 0

    override fun onCreate(estado: Bundle?) {
        super.onCreate(estado)
        idRuta = intent.getIntExtra("ruta", 0)
        val p = Pantalla(this, "Reportes de la ruta", "Última hora")
        p.contenido.agregar(boton("⚠ Enviar una alerta", Colores.NARANJA) {
            irA(UIAlertarNovedad::class.java) { putExtra("ruta", idRuta); putExtra("nombre", p.subtituloView.text.toString()) }
        }, 12)
        lista = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        p.contenido.agregar(lista, 6)
        pestanasPasajero(p, "")
        this.p = p
    }

    private var p: Pantalla? = null

    override fun onResume() { super.onResume(); cargar() }

    private fun cargar(): Job = tarea {
        val r = api.reportes(idRuta)
        p?.subtitulo(r.ruta)
        lista.removeAllViews()
        r.abordajes.forEach { a -> lista.agregar(cajaAviso("🚌 Bus ${a.bus}: ${a.pasajeros} pasajero(s) confirmaron que van a bordo (último a las ${a.ultima})", Colores.VERDE_CLARO), 8) }
        r.mensaje?.let { lista.agregar(cajaAviso(it), 12) }
        r.reportes.forEach { lista.agregar(tarjetaReporte(it), 10) }
    }

    private fun tarjetaReporte(r: Reporte) = tarjeta().apply {
        val icono = when (r.tipo) { "ALERTA" -> "⚠"; "NOVEDAD" -> "🔧"; else -> "👥" }
        addView(texto("$icono ${r.categoria ?: ""}" + (r.bus?.let { " · Bus $it" } ?: ""), 17f, negrita = true))
        addView(texto("${r.hace} · ${r.hora} · ${if (r.origen == "Conductor") "Reportado por el conductor" else "Reportado por un pasajero"}", 13f, Colores.GRIS))
        r.comentario?.let { addView(texto(it, 15f)) }
        if (r.tiene_foto && r.id_reporte != null) agregar(botonBorde("Ver foto") { verFoto(r.id_reporte) }, 6)
        if (r.origen == "Pasajero" && r.id_reporte != null) {
            agregar(texto(ValidadorReporte.precision(r.votos_si, r.votos_no), 13f, Colores.GRIS), 6)
            if (!r.propio) {
                val fila = LinearLayout(context).apply { orientation = LinearLayout.HORIZONTAL }
                fila.addView(botonBorde(if (r.mi_voto == true) "✔ Es preciso" else "👍 Es preciso") { votar(r.id_reporte, true) },
                    LinearLayout.LayoutParams(0, -2, 1f).apply { rightMargin = dp(6) })
                fila.addView(botonBorde(if (r.mi_voto == false) "✔ No es preciso" else "👎 No es preciso", Colores.ROJO) { votar(r.id_reporte, false) },
                    LinearLayout.LayoutParams(0, -2, 1f))
                agregar(fila, 6)
            } else agregar(texto("Tu reporte", 13f, Colores.VERDE, true), 4)
        }
    }

    private fun votar(id: Int, precisa: Boolean) = tarea {
        val r = api.calificar(id, Voto(precisa))
        aviso(r.mensaje + if (r.oculto) ". El reporte se ocultó por impreciso" else "")
        cargar()
    }

    private fun verFoto(id: Int) = tarea {
        val bytes = api.fotoReporte(id).bytes()
        val img = ImageView(this).apply { setImageBitmap(BitmapFactory.decodeByteArray(bytes, 0, bytes.size)); adjustViewBounds = true }
        AlertDialog.Builder(this).setView(img).setPositiveButton("Cerrar", null).show()
    }
}
