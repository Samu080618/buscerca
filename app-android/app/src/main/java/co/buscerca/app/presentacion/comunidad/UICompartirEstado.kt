package co.buscerca.app.presentacion.comunidad

import android.content.Intent
import android.graphics.Bitmap
import android.os.Bundle
import android.provider.MediaStore
import android.text.InputFilter
import android.text.InputType
import android.util.Base64
import android.view.View
import android.widget.ImageView
import android.widget.RadioButton
import android.widget.RadioGroup
import co.buscerca.app.datos.EstadoBus
import co.buscerca.app.dominio.ValidadorReporte
import co.buscerca.app.presentacion.*
import java.io.ByteArrayOutputStream

/** CU-402 Compartir estado del bus (HU-0402): estado, comentario y foto opcional (RN-402). */
class UICompartirEstado : PantallaBase() {
    private lateinit var vista: ImageView
    private var foto: ByteArray? = null

    override fun onCreate(estado0: Bundle?) {
        super.onCreate(estado0)
        val idRecorrido = intent.getIntExtra("recorrido", 0)
        val p = Pantalla(this, "¿Cómo va el bus ${intent.getStringExtra("bus") ?: ""}?", "Lo verán los pasajeros de la ruta por 30 minutos")
        val c = p.contenido
        c.agregar(texto("Estado del bus", 14f, Colores.GRIS, true), 16)
        val grupo = RadioGroup(this); c.agregar(grupo, 4)
        val opciones = mutableMapOf<Int, String>()
        c.agregar(texto("Comentario (opcional)", 14f, Colores.GRIS, true), 12)
        val comentario = campo("Ej.: van 10 personas de pie", InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_MULTI_LINE).apply {
            filters = arrayOf(InputFilter.LengthFilter(ValidadorReporte.MAX_COMENTARIO)); minLines = 2; setSingleLine(false)
        }
        c.agregar(comentario, 4)
        c.agregar(botonBorde("📷 Tomar foto (opcional)") {
            try { startActivityForResult(Intent(MediaStore.ACTION_IMAGE_CAPTURE), 42) } catch (_: Exception) { aviso("No se encontró la cámara") }
        }, 12)
        vista = ImageView(this).apply { visibility = View.GONE; adjustViewBounds = true }
        c.agregar(vista, 8)
        val error = texto("", 14f, Colores.ROJO); c.agregar(error, 8)
        val enviar = boton("Compartir") {}
        enviar.setOnClickListener {
            val elegido = opciones[grupo.checkedRadioButtonId]
            val msg = ValidadorReporte.estado(elegido) ?: ValidadorReporte.foto(foto?.size)
            if (msg != null) { error.text = msg; return@setOnClickListener }
            enviar.isEnabled = false
            tarea({ _, m -> enviar.isEnabled = true; error.text = m }) {
                val r = api.compartirEstado(idRecorrido, EstadoBus(elegido, comentario.text.toString().ifBlank { null },
                    foto?.let { Base64.encodeToString(it, Base64.NO_WRAP) }))
                aviso(r.mensaje); finish()
            }
        }
        c.agregar(enviar, 8)
        c.agregar(botonBorde("Cancelar") { finish() }, 8)
        tarea({ _, m -> error.text = m }) {
            api.opcionesComunidad().estados_bus.forEach { e ->
                val rb = RadioButton(this).apply { text = e; textSize = 16f; id = View.generateViewId() }
                opciones[rb.id] = e; grupo.addView(rb)
            }
        }
    }

    @Deprecated("API de Activity")
    override fun onActivityResult(codigo: Int, resultado: Int, datos: Intent?) {
        super.onActivityResult(codigo, resultado, datos)
        @Suppress("DEPRECATION") val bmp = datos?.extras?.get("data") as? Bitmap ?: return
        val salida = ByteArrayOutputStream(); bmp.compress(Bitmap.CompressFormat.JPEG, 85, salida)
        foto = salida.toByteArray()
        vista.setImageBitmap(bmp); vista.visibility = View.VISIBLE
    }
}
