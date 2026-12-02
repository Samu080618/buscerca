package co.buscerca.app.presentacion.comunidad

import android.os.Bundle
import android.text.InputFilter
import android.text.InputType
import android.view.View
import android.widget.RadioButton
import android.widget.RadioGroup
import co.buscerca.app.datos.NuevaAlerta
import co.buscerca.app.dominio.ValidadorReporte
import co.buscerca.app.presentacion.*

/** CU-403 Alertar novedad en la vía (HU-0403): demora, desvío, vía bloqueada, accidente u otro (RN-403). */
class UIAlertarNovedad : PantallaBase() {
    override fun onCreate(estado: Bundle?) {
        super.onCreate(estado)
        val idRuta = intent.getIntExtra("ruta", 0)
        val p = Pantalla(this, "Alertar a la ruta", intent.getStringExtra("nombre") ?: "La alerta dura 60 minutos")
        val c = p.contenido
        c.agregar(texto("¿Qué está pasando?", 14f, Colores.GRIS, true), 16)
        val grupo = RadioGroup(this); c.agregar(grupo, 4)
        val tipos = mutableMapOf<Int, String>()
        c.agregar(texto("Comentario (obligatorio si eliges Otro)", 14f, Colores.GRIS, true), 12)
        val comentario = campo("Ej.: derrumbe en Barandillas, paso a un carril", InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_MULTI_LINE).apply {
            filters = arrayOf(InputFilter.LengthFilter(ValidadorReporte.MAX_COMENTARIO)); minLines = 3; setSingleLine(false)
        }
        c.agregar(comentario, 4)
        c.agregar(cajaAviso("Puedes enviar máximo 3 alertas por hora. Los demás pasajeros podrán calificar si tu alerta es precisa."), 12)
        val error = texto("", 14f, Colores.ROJO); c.agregar(error, 8)
        val enviar = boton("Enviar alerta", Colores.NARANJA) {}
        enviar.setOnClickListener {
            val tipo = tipos[grupo.checkedRadioButtonId]
            ValidadorReporte.alerta(tipo, comentario.text.toString())?.let { error.text = it; return@setOnClickListener }
            enviar.isEnabled = false
            val pos = UIConfirmarAbordaje.ubicacionReal(this)
            tarea({ _, m -> enviar.isEnabled = true; error.text = m }) {
                val r = api.alertar(idRuta, NuevaAlerta(tipo, comentario.text.toString().ifBlank { null }, pos?.first, pos?.second))
                aviso(r.mensaje); finish()
            }
        }
        c.agregar(enviar, 8)
        c.agregar(botonBorde("Cancelar") { finish() }, 8)
        tarea({ _, m -> error.text = m }) {
            api.opcionesComunidad().tipos_alerta.forEach { t ->
                val rb = RadioButton(this).apply { text = t; textSize = 16f; id = View.generateViewId() }
                tipos[rb.id] = t; grupo.addView(rb)
            }
        }
    }
}
