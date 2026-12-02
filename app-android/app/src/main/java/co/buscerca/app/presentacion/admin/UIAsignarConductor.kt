package co.buscerca.app.presentacion.admin

import android.os.Bundle
import android.widget.LinearLayout
import android.widget.Spinner
import co.buscerca.app.datos.DatosAsignacion
import co.buscerca.app.datos.NuevaAsignacion
import co.buscerca.app.presentacion.*
import kotlinx.coroutines.Job

/** CU-502 Asignar conductor a vehículo (HU-0502): un vehículo por conductor y un conductor por vehículo (RN-502). */
class UIAsignarConductor : PantallaBase() {
    private lateinit var conductores: Spinner
    private lateinit var vehiculos: Spinner
    private lateinit var lista: LinearLayout
    private var datos: DatosAsignacion? = null
    private var idConductor: Int? = null
    private var idVehiculo: Int? = null

    override fun onCreate(estado: Bundle?) {
        super.onCreate(estado)
        val p = Pantalla(this, "Asignar vehículo", "Cada conductor maneja un solo vehículo")
        val c = p.contenido
        conductores = Spinner(this); vehiculos = Spinner(this)
        c.agregar(texto("Conductor", 14f, Colores.GRIS, true), 16); c.agregar(conductores, 4)
        c.agregar(texto("Vehículo", 14f, Colores.GRIS, true), 12); c.agregar(vehiculos, 4)
        val error = texto("", 14f, Colores.ROJO); c.agregar(error, 8)
        c.agregar(boton("Asignar") {
            error.text = ""
            if (idConductor == null || idVehiculo == null) { error.text = "Selecciona el conductor y el vehículo"; return@boton }
            tarea({ _, m -> error.text = m }) { aviso(api.asignar(NuevaAsignacion(idConductor, idVehiculo)).mensaje); cargar() }
        }, 8)
        c.agregar(texto("Asignaciones vigentes", 16f, Colores.TEXTO, true), 20)
        lista = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        c.agregar(lista, 4)
        pestanasAdmin(p, "asignar")
        cargar()
    }

    private fun cargar(): Job = tarea {
        val d = api.asignaciones(); datos = d
        conductores.adapter = adaptador(listOf("Selecciona el conductor") + d.conductores.map { it.toString() })
        vehiculos.adapter = adaptador(listOf("Selecciona el vehículo") + d.vehiculos.map { it.toString() })
        conductores.onItemSelectedListener = seleccion { idConductor = if (it == 0) null else d.conductores[it - 1].id_usuario }
        vehiculos.onItemSelectedListener = seleccion { idVehiculo = if (it == 0) null else d.vehiculos[it - 1].id_vehiculo }
        lista.removeAllViews()
        if (d.asignaciones.isEmpty()) lista.agregar(cajaAviso("No hay vehículos asignados."), 8)
        d.asignaciones.forEach { a ->
            lista.agregar(tarjeta().apply {
                addView(texto("Bus ${a.numero_interno} · ${a.placa}", 17f, negrita = true))
                addView(texto("${a.conductor} · desde ${a.fecha_inicio.take(10)}", 14f, Colores.GRIS))
                agregar(botonBorde("Terminar asignación", Colores.ROJO) {
                    confirmar("Terminar asignación", "¿${a.conductor} deja de tener asignado el bus ${a.numero_interno}?", "Terminar") {
                        tarea { aviso(api.liberarAsignacion(a.id_asignacion).mensaje); cargar() }
                    }
                }, 6)
            }, 8)
        }
    }
}
