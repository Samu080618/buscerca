package co.buscerca.app.presentacion.admin

import android.os.Bundle
import android.text.InputType
import android.widget.LinearLayout
import android.widget.Spinner
import co.buscerca.app.datos.RecorridoHistorial
import co.buscerca.app.dominio.ValidadorRuta
import co.buscerca.app.presentacion.*
import java.time.LocalDate

/** CU-505 Consultar historial de recorridos (HU-0505): rango de máximo 31 días y filtro por ruta (RN-505). */
class UIHistorial : PantallaBase() {
    private lateinit var lista: LinearLayout
    private var idRuta: Int? = null

    override fun onCreate(estado: Bundle?) {
        super.onCreate(estado)
        val p = Pantalla(this, "Historial de recorridos", "Máximo 31 días por consulta")
        val c = p.contenido
        val hoy = LocalDate.now()
        val desde = campo("Desde (AAAA-MM-DD)", InputType.TYPE_CLASS_DATETIME).apply { setText(hoy.minusDays(6).toString()) }
        val hasta = campo("Hasta (AAAA-MM-DD)", InputType.TYPE_CLASS_DATETIME).apply { setText(hoy.toString()) }
        val rutas = Spinner(this)
        c.agregar(texto("Desde", 14f, Colores.GRIS, true), 14); c.agregar(desde, 4)
        c.agregar(texto("Hasta", 14f, Colores.GRIS, true), 10); c.agregar(hasta, 4)
        c.agregar(texto("Ruta", 14f, Colores.GRIS, true), 10); c.agregar(rutas, 4)
        val error = texto("", 14f, Colores.ROJO); c.agregar(error, 8)
        lista = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        c.agregar(boton("Consultar") {
            error.text = ""
            val d = runCatching { LocalDate.parse(desde.text.toString().trim()) }.getOrNull()
            val h = runCatching { LocalDate.parse(hasta.text.toString().trim()) }.getOrNull()
            if (d == null || h == null) { error.text = "Escribe las fechas como AAAA-MM-DD"; return@boton }
            ValidadorRuta.rangoHistorial(d, h)?.let { error.text = it; return@boton }
            tarea({ _, m -> error.text = m }) {
                val r = api.historial(d.toString(), h.toString(), idRuta, null)
                lista.removeAllViews()
                lista.agregar(cajaAviso("${r.total} recorridos · ${r.horas_totales} horas de servicio finalizadas", Colores.VERDE_CLARO), 8)
                r.mensaje?.let { lista.agregar(cajaAviso(it), 8) }
                r.recorridos.forEach { lista.agregar(tarjeta(it), 8) }
            }
        }, 8)
        c.agregar(lista, 8)
        pestanasAdmin(p, "historial")
        tarea {
            val rs = api.rutasAdmin()
            rutas.adapter = adaptador(listOf("Todas las rutas") + rs.map { it.toString() })
            rutas.onItemSelectedListener = seleccion { idRuta = if (it == 0) null else rs[it - 1].id_ruta }
        }
    }

    private fun tarjeta(r: RecorridoHistorial) = tarjeta().apply {
        addView(texto("${r.ruta_codigo} · Bus ${r.numero_interno} · ${r.conductor}", 16f, negrita = true))
        addView(texto("${r.fecha_inicio.replace('T', ' ').take(16)} → ${r.fecha_fin?.replace('T', ' ')?.substring(11, 16) ?: "en curso"} · ${r.duracion_min} min", 14f, Colores.GRIS))
        addView(texto("${r.ubicaciones} ubicaciones · velocidad promedio ${r.velocidad_promedio?.let { "$it km/h" } ?: "sin datos"} · ${r.novedades} novedades", 14f, Colores.GRIS))
        addView(texto(r.estado, 13f, if (r.estado == "FINALIZADO") Colores.GRIS else Colores.VERDE, true))
    }
}
