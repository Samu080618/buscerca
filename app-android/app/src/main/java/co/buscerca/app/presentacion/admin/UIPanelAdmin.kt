package co.buscerca.app.presentacion.admin

import android.os.Bundle
import android.widget.LinearLayout
import co.buscerca.app.datos.RutaAdmin
import co.buscerca.app.presentacion.*
import kotlinx.coroutines.Job

/** Panel del administrador (Módulo 05): lista de rutas con su estado, paraderos y recorridos. */
class UIPanelAdmin : PantallaBase() {
    private lateinit var lista: LinearLayout

    override fun onCreate(estado: Bundle?) {
        super.onCreate(estado)
        val p = Pantalla(this, "Rutas", "Hola, ${sesion.nombre ?: "administrador"}")
        p.contenido.agregar(boton("+ Nueva ruta") { irA(UIEditarRuta::class.java) }, 12)   // HU-0501
        lista = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        p.contenido.agregar(lista, 6)
        pestanasAdmin(p, "rutas")
    }

    override fun onResume() { super.onResume(); cargar() }

    private fun cargar(): Job = tarea {
        val rutas = api.rutasAdmin()
        lista.removeAllViews()
        lista.agregar(texto("${rutas.size} rutas · ${rutas.count { it.estado == "Activa" }} activas", 14f, Colores.GRIS, true), 8)
        rutas.forEach { lista.agregar(tarjetaRuta(it), 10) }
    }

    private fun tarjetaRuta(r: RutaAdmin) = tarjeta().apply {
        addView(texto("${r.codigo} ${r.nombre}", 17f, negrita = true))
        addView(texto("${r.origen} → ${r.destino} · Tarifa $${"%,d".format(r.tarifa).replace(',', '.')}", 14f, Colores.GRIS))
        addView(texto("${r.paraderos} paraderos · ${r.recorridos} recorridos" + if (r.en_curso > 0) " · ${r.en_curso} en curso" else "", 14f, Colores.GRIS))
        addView(texto(r.estado, 14f, if (r.estado == "Activa") Colores.VERDE else Colores.ROJO, true))
        setOnClickListener { irA(UIEditarRuta::class.java) { putExtra("ruta", r.id_ruta) } }
    }
}
