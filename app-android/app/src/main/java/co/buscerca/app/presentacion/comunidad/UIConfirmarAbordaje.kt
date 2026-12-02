package co.buscerca.app.presentacion.comunidad

import android.Manifest
import android.app.AlertDialog
import android.content.pm.PackageManager
import android.location.LocationManager
import co.buscerca.app.datos.Posicion
import co.buscerca.app.presentacion.PantallaBase

/** CU-401 Confirmar abordaje (HU-0401): el pasajero confirma que va dentro del bus (RN-401: a máximo 150 m). */
object UIConfirmarAbordaje {
    fun confirmar(p: PantallaBase, idRecorrido: Int, numeroBus: String) {
        if (p.checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) != PackageManager.PERMISSION_GRANTED) {
            p.requestPermissions(arrayOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION), 41)
            p.aviso("Permite la ubicación y vuelve a tocar \"Voy en este bus\""); return
        }
        val pos = ubicacionReal(p)
        p.confirmar("Confirmar abordaje", "¿Vas dentro del bus $numeroBus? Tu ubicación ayuda a los demás pasajeros a saber dónde va.", "Sí, voy en el bus") {
            p.tarea {
                val r = p.api.confirmarAbordaje(idRecorrido, Posicion(pos?.first, pos?.second))
                AlertDialog.Builder(p).setTitle(r.mensaje)
                    .setMessage("Bus $numeroBus · ${r.confirmaciones} pasajero(s) lo confirmaron.\n¿Quieres contar cómo va el bus?")
                    .setNegativeButton("Ahora no", null)
                    .setPositiveButton("Compartir estado") { _, _ ->
                        p.irA(UICompartirEstado::class.java) { putExtra("recorrido", idRecorrido); putExtra("bus", numeroBus) }
                    }.show()
            }
        }
    }

    fun ubicacionReal(p: PantallaBase): Pair<Double, Double>? = try {
        val lm = p.getSystemService(LocationManager::class.java)
        listOf(LocationManager.GPS_PROVIDER, LocationManager.NETWORK_PROVIDER).firstNotNullOfOrNull { lm.getLastKnownLocation(it) }
            ?.let { it.latitude to it.longitude }
    } catch (_: SecurityException) { null }
}
