package co.buscerca.app.presentacion.admin

import android.app.AlertDialog
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.text.InputType
import android.view.ViewGroup.LayoutParams.MATCH_PARENT
import android.widget.LinearLayout
import co.buscerca.app.datos.NuevoParadero
import co.buscerca.app.datos.RutaAdmin
import co.buscerca.app.dominio.ValidadorRuta
import co.buscerca.app.presentacion.*
import org.osmdroid.config.Configuration
import org.osmdroid.events.MapEventsReceiver
import org.osmdroid.tileprovider.tilesource.TileSourceFactory
import org.osmdroid.util.GeoPoint
import org.osmdroid.views.MapView
import org.osmdroid.views.overlay.MapEventsOverlay
import org.osmdroid.views.overlay.Marker
import org.osmdroid.views.overlay.Polyline

/** CU-503 Registrar paradero oficial (HU-0503): el administrador toca el mapa y completa los datos (RN-503). */
class UIParaderosMapa : PantallaBase() {
    private lateinit var mapa: MapView
    private lateinit var info: android.widget.TextView
    private var idRuta = 0

    override fun onCreate(estado: Bundle?) {
        super.onCreate(estado)
        Configuration.getInstance().userAgentValue = packageName
        idRuta = intent.getIntExtra("ruta", 0)
        val p = Pantalla(this, "Paraderos", "Toca el mapa donde está el paradero", desplazable = false)
        p.contenido.setPadding(0, 0, 0, 0)
        mapa = MapView(this).apply { setTileSource(TileSourceFactory.MAPNIK); setMultiTouchControls(true); controller.setZoom(13.0); controller.setCenter(GeoPoint(5.0610, -73.9790)) }
        p.contenido.addView(mapa, LinearLayout.LayoutParams(MATCH_PARENT, 0, 1f))
        info = texto("", 15f, Colores.TEXTO, true).apply { setBackgroundColor(Color.WHITE); setPadding(dp(16), dp(10), dp(16), dp(12)) }
        p.contenido.addView(info)
        pestanasAdmin(p, "")
        cargar(p)
    }

    override fun onResume() { super.onResume(); mapa.onResume() }
    override fun onPause() { mapa.onPause(); super.onPause() }

    private fun cargar(p: Pantalla) = tarea {
        val r = api.rutaAdmin(idRuta)
        p.tituloView.text = "Paraderos ${r.codigo}"
        dibujar(r)
    }

    private fun punto(color: Int) = GradientDrawable().apply { shape = GradientDrawable.OVAL; setColor(color); setStroke(dp(3), Color.WHITE); setSize(dp(18), dp(18)) }

    private fun dibujar(r: RutaAdmin) {
        mapa.overlays.clear()
        mapa.overlays.add(MapEventsOverlay(object : MapEventsReceiver {
            override fun singleTapConfirmedHelper(g: GeoPoint): Boolean { formulario(g, r); return true }
            override fun longPressHelper(g: GeoPoint) = false
        }))
        val ps = r.lista_paraderos.orEmpty()
        if (ps.size >= 2) mapa.overlays.add(Polyline(mapa).apply { setPoints(ps.map { GeoPoint(it.latitud, it.longitud) }); outlinePaint.color = Colores.VERDE; outlinePaint.strokeWidth = dp(5).toFloat() })
        ps.forEach { pa ->
            mapa.overlays.add(Marker(mapa).apply { position = GeoPoint(pa.latitud, pa.longitud); title = "${pa.orden}. ${pa.nombre} (km ${pa.km_desde_inicio})"; icon = punto(Colores.VERDE_OSCURO); setAnchor(Marker.ANCHOR_CENTER, Marker.ANCHOR_CENTER) })
        }
        ps.lastOrNull()?.let { mapa.controller.setCenter(GeoPoint(it.latitud, it.longitud)) }
        info.text = if (ps.isEmpty()) "Sin paraderos. Toca el mapa para registrar el primero." else ps.joinToString("\n") { "${it.orden}. ${it.nombre} · km ${it.km_desde_inicio}" }
        mapa.invalidate()
    }

    private fun formulario(g: GeoPoint, r: RutaAdmin) {
        val caja = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dp(20), dp(8), dp(20), 0) }
        val nombre = campo("Nombre del paradero"); val vereda = campo("Vereda (opcional)"); val municipio = campo("Municipio").apply { setText("Cogua") }
        val orden = campo("Orden en la ruta", InputType.TYPE_CLASS_NUMBER).apply { setText(((r.lista_paraderos?.size ?: 0) + 1).toString()) }
        listOf(nombre, vereda, municipio, orden).forEach { caja.agregar(it, 6) }
        AlertDialog.Builder(this).setTitle("Nuevo paradero").setMessage("Lat %.5f, Lon %.5f".format(g.latitude, g.longitude)).setView(caja)
            .setNegativeButton("Cancelar", null).setPositiveButton("Registrar") { _, _ ->
                ValidadorRuta.paradero(nombre.text.toString(), municipio.text.toString(), g.latitude, g.longitude)?.let { aviso(it); return@setPositiveButton }
                tarea {
                    val res = api.registrarParadero(idRuta, NuevoParadero(nombre.text.toString(), vereda.text.toString().ifBlank { null }, municipio.text.toString(),
                        g.latitude, g.longitude, orden.text.toString().toIntOrNull()))
                    aviso(res.mensaje); dibujar(res.ruta)
                }
            }.show()
    }
}
