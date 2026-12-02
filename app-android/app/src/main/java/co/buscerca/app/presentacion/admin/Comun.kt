package co.buscerca.app.presentacion.admin

import android.view.View
import android.widget.AdapterView
import android.widget.ArrayAdapter
import co.buscerca.app.presentacion.Pantalla
import co.buscerca.app.presentacion.PantallaBase

/** Barra inferior del administrador (Módulo 05). */
fun PantallaBase.pestanasAdmin(p: Pantalla, activa: String) {
    p.pestana("🛣 Rutas", activa == "rutas") { if (activa != "rutas") irA(UIPanelAdmin::class.java, limpiar = true) }
    p.pestana("🚌 Asignar", activa == "asignar") { if (activa != "asignar") irA(UIAsignarConductor::class.java) }
    p.pestana("📋 Historial", activa == "historial") { if (activa != "historial") irA(UIHistorial::class.java) }
    p.pestana("👤 Perfil", activa == "perfil") { irA(co.buscerca.app.presentacion.cuenta.UIPerfil::class.java) }
}

fun PantallaBase.adaptador(items: List<String>) = ArrayAdapter(this, android.R.layout.simple_spinner_dropdown_item, items)

fun seleccion(f: (Int) -> Unit) = object : AdapterView.OnItemSelectedListener {
    override fun onItemSelected(p: AdapterView<*>?, v: View?, pos: Int, id: Long) = f(pos)
    override fun onNothingSelected(p: AdapterView<*>?) = Unit
}
