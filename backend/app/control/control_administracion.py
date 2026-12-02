"""Módulo 05: Gestión administrativa de rutas (Sprint 5).
CU-501 Crear ruta, CU-502 Asignar conductor a vehículo, CU-503 Registrar paradero oficial,
CU-504 Modificar o eliminar ruta y CU-505 Consultar historial de recorridos (RN-501 a RN-506)."""
import re
from datetime import date, datetime, timedelta

from app import reloj
from app.control.control_busqueda import normalizar
from app.entidades.asignacion import AsignacionVehiculo
from app.entidades.paradero import AdminParadero, RutaParadero
from app.entidades.recorrido import Recorrido
from app.entidades.ruta import Ruta
from app.entidades.usuario import Conductor
from app.entidades.vehiculo import Vehiculo
from app.errores import ErrorNegocio

CODIGO = re.compile(r"^R-\d{2}$")                        # RN-501
TARIFA_MAX = 20000
VEL_MIN, VEL_MAX = 5, 80
MIN_PARADEROS_ACTIVA = 2                                 # RN-501 / RN-504
ZONA = {"lat": (4.50, 5.60), "lon": (-74.50, -73.40)}    # RN-503: área de servicio (Sabana Centro y norte de Cundinamarca)
DISTANCIA_MIN_PARADEROS_M = 30                           # RN-503
MAX_DIAS_HISTORIAL = 31                                  # RN-505


def _texto(v, campo, minimo, maximo):
    v = (v or "").strip()
    if not (minimo <= len(v) <= maximo):
        raise ErrorNegocio(400, f"{campo} debe tener entre {minimo} y {maximo} caracteres")
    return v


def _validar_tarifa_velocidad(tarifa, velocidad):
    if tarifa is not None and not (0 <= tarifa <= TARIFA_MAX):
        raise ErrorNegocio(400, "La tarifa debe estar entre 0 y 20.000 pesos")
    if velocidad is not None and not (VEL_MIN <= velocidad <= VEL_MAX):
        raise ErrorNegocio(400, "La velocidad histórica debe estar entre 5 y 80 km/h")


def _ruta(bd, id_ruta):
    r = Ruta.resumen_admin(bd, id_ruta)
    if not r:
        raise ErrorNegocio(404, "Ruta no encontrada")
    return r[0]


class ControlRutas:
    @staticmethod
    def listar(bd):
        return Ruta.resumen_admin(bd)

    @staticmethod
    def consultar(bd, id_ruta):
        r = _ruta(bd, id_ruta)
        return {**r, "lista_paraderos": [{**p, "latitud": float(p["latitud"]), "longitud": float(p["longitud"])}
                                         for p in RutaParadero.paraderos_de_ruta(bd, id_ruta)]}

    @staticmethod
    def crear_ruta(bd, codigo, nombre, origen, destino, tarifa, velocidad) -> dict:
        """CU-501 (HU-0501): código R-NN único; la ruta nace Inactiva hasta tener 2 paraderos (RN-501)."""
        codigo = (codigo or "").strip().upper()
        if not CODIGO.match(codigo):
            raise ErrorNegocio(400, "El código debe tener el formato R-NN, por ejemplo R-13")
        nombre = _texto(nombre, "El nombre", 5, 60)
        origen = _texto(origen, "El origen", 3, 60)
        destino = _texto(destino, "El destino", 3, 60)
        if normalizar(origen) == normalizar(destino):
            raise ErrorNegocio(400, "El origen y el destino deben ser diferentes")
        tarifa = 0 if tarifa is None else tarifa
        velocidad = 25 if velocidad is None else velocidad
        _validar_tarifa_velocidad(tarifa, velocidad)
        if Ruta.existe_codigo(bd, codigo):
            raise ErrorNegocio(409, f"Ya existe una ruta con el código {codigo}")
        id_ruta = Ruta.crear(bd, codigo, nombre, origen, destino, tarifa, velocidad)
        return {**_ruta(bd, id_ruta), "mensaje": "Ruta creada. Registra al menos 2 paraderos para activarla"}

    @staticmethod
    def modificar_ruta(bd, id_ruta, cambios: dict) -> dict:
        """CU-504 (HU-0504): el código no cambia; para activar se necesitan 2 paraderos y no se inactiva con buses en curso (RN-504)."""
        actual = _ruta(bd, id_ruta)
        campos = {}
        for k, (minimo, maximo, etiqueta) in {"nombre": (5, 60, "El nombre"), "origen": (3, 60, "El origen"), "destino": (3, 60, "El destino")}.items():
            if cambios.get(k) is not None:
                campos[k] = _texto(cambios[k], etiqueta, minimo, maximo)
        if normalizar(campos.get("origen", actual["origen"])) == normalizar(campos.get("destino", actual["destino"])):
            raise ErrorNegocio(400, "El origen y el destino deben ser diferentes")
        _validar_tarifa_velocidad(cambios.get("tarifa"), cambios.get("velocidad_historica_kmh"))
        if cambios.get("tarifa") is not None:
            campos["tarifa"] = cambios["tarifa"]
        if cambios.get("velocidad_historica_kmh") is not None:
            campos["velocidad_historica_kmh"] = cambios["velocidad_historica_kmh"]
        estado = cambios.get("estado")
        if estado is not None and estado != actual["estado"]:
            if estado not in ("Activa", "Inactiva"):
                raise ErrorNegocio(400, "Estado no válido")
            if estado == "Activa" and actual["paraderos"] < MIN_PARADEROS_ACTIVA:
                raise ErrorNegocio(409, "Para activar la ruta registra al menos 2 paraderos")
            if estado == "Inactiva" and actual["en_curso"] > 0:
                raise ErrorNegocio(409, "La ruta tiene buses en curso; espera a que terminen")
            campos["estado"] = estado
        if not campos:
            raise ErrorNegocio(400, "No hay cambios para guardar")
        Ruta.actualizar(bd, id_ruta, campos)
        return {**_ruta(bd, id_ruta), "mensaje": "Cambios guardados"}

    @staticmethod
    def eliminar_ruta(bd, id_ruta) -> dict:
        """CU-504 (HU-0504): con recorridos registrados la ruta se inactiva para conservar el historial; sin recorridos se borra (RN-504)."""
        r = _ruta(bd, id_ruta)
        if r["en_curso"] > 0:
            raise ErrorNegocio(409, "La ruta tiene buses en curso; espera a que terminen")
        if r["recorridos"] > 0:
            Ruta.actualizar(bd, id_ruta, {"estado": "Inactiva"})
            return {"id_ruta": id_ruta, "eliminada": False, "estado": "Inactiva",
                    "mensaje": "La ruta tiene recorridos en el historial: se inactivó en lugar de eliminarse"}
        Ruta.eliminar(bd, id_ruta)
        return {"id_ruta": id_ruta, "eliminada": True, "mensaje": "Ruta eliminada"}


class ControlParaderos:
    @staticmethod
    def registrar_paradero(bd, id_ruta, nombre, vereda, municipio, lat, lon, orden) -> dict:
        """CU-503 (HU-0503): punto dentro del área de servicio, sin otro paradero a menos de 30 m en la ruta;
        se recalcula el trazado y el kilómetro de cada paradero (RN-503)."""
        _ruta(bd, id_ruta)
        nombre = _texto(nombre, "El nombre del paradero", 3, 80)
        municipio = _texto(municipio, "El municipio", 3, 60)
        vereda = (vereda or "").strip() or None
        if lat is None or lon is None:
            raise ErrorNegocio(400, "Marca el paradero en el mapa")
        if not (ZONA["lat"][0] <= lat <= ZONA["lat"][1] and ZONA["lon"][0] <= lon <= ZONA["lon"][1]):
            raise ErrorNegocio(400, "El punto está fuera del área de servicio")
        cerca = AdminParadero.cercano_en_ruta(bd, id_ruta, lat, lon, DISTANCIA_MIN_PARADEROS_M)
        if cerca:
            raise ErrorNegocio(409, f"Ya existe el paradero {cerca['nombre']} a menos de 30 m en esta ruta")
        n = AdminParadero.contar_en_ruta(bd, id_ruta)
        orden = n + 1 if orden is None else orden
        if not (1 <= orden <= n + 1):
            raise ErrorNegocio(400, f"El orden debe estar entre 1 y {n + 1}")
        id_p = AdminParadero.crear(bd, nombre, normalizar(nombre), vereda, municipio, lat, lon)
        AdminParadero.agregar_a_ruta(bd, id_ruta, id_p, orden)
        Ruta.recalcular_trazado(bd, id_ruta)
        ruta = ControlRutas.consultar(bd, id_ruta)
        return {"id_paradero": id_p, "orden": orden, "ruta": ruta,
                "mensaje": "Paradero registrado" + ("" if ruta["paraderos"] >= MIN_PARADEROS_ACTIVA else ". Falta 1 paradero para poder activar la ruta")}


class ControlAsignacion:
    @staticmethod
    def listar(bd):
        return {"conductores": Conductor.listar_activos(bd), "vehiculos": Vehiculo.listar_con_asignacion(bd),
                "asignaciones": AsignacionVehiculo.listar_activas(bd)}

    @staticmethod
    def asignar(bd, id_conductor, id_vehiculo) -> dict:
        """CU-502 (HU-0502): un conductor con un solo vehículo y un vehículo con un solo conductor; la asignación nueva
        cierra las anteriores; no se cambia un vehículo o un conductor con recorrido en curso (RN-502)."""
        if not id_conductor or not id_vehiculo:
            raise ErrorNegocio(400, "Selecciona el conductor y el vehículo")
        cond = Conductor.consultar_activo(bd, id_conductor)
        if cond is None:
            raise ErrorNegocio(400, "El usuario no es un conductor activo")
        veh = Vehiculo.consultar(bd, id_vehiculo)
        if veh is None:
            raise ErrorNegocio(404, "Vehículo no encontrado")
        if Vehiculo.en_curso(bd, id_vehiculo) or Recorrido.consultar_activo(bd, id_conductor):
            raise ErrorNegocio(409, "No se puede cambiar la asignación durante un recorrido en curso")
        ahora = reloj.ahora()
        previa_c = AsignacionVehiculo.activa_de_conductor(bd, id_conductor)
        if previa_c and previa_c["id_vehiculo"] == id_vehiculo:
            raise ErrorNegocio(409, f"{cond['nombre']} ya tiene asignado el vehículo {veh['numero_interno']}")
        previa_v = AsignacionVehiculo.activa_de_vehiculo(bd, id_vehiculo)
        for previa in (previa_c, previa_v):
            if previa:
                AsignacionVehiculo.cerrar(bd, previa["id_asignacion"], ahora)
        id_a = AsignacionVehiculo.crear(bd, id_conductor, id_vehiculo, ahora)
        aviso = f" (antes lo tenía {previa_v['nombre']})" if previa_v else ""
        return {"id_asignacion": id_a, "conductor": cond["nombre"], "vehiculo": veh["numero_interno"],
                "mensaje": f"Vehículo {veh['numero_interno']} asignado a {cond['nombre']}{aviso}"}

    @staticmethod
    def liberar(bd, id_asignacion) -> dict:
        a = AsignacionVehiculo.consultar(bd, id_asignacion)
        if a is None or not a["activa"]:
            raise ErrorNegocio(404, "Asignación no encontrada")
        if Vehiculo.en_curso(bd, a["id_vehiculo"]):
            raise ErrorNegocio(409, "No se puede cambiar la asignación durante un recorrido en curso")
        AsignacionVehiculo.cerrar(bd, id_asignacion, reloj.ahora())
        return {"mensaje": "Asignación terminada"}


class ControlHistorial:
    @staticmethod
    def consultar_historial(bd, desde: date | None, hasta: date | None, id_ruta=None, id_conductor=None) -> dict:
        """CU-505 (HU-0505): recorridos EN CURSO y FINALIZADOS en un rango de máximo 31 días (RN-505)."""
        hoy = reloj.ahora().date()
        hasta = hasta or hoy
        desde = desde or hasta - timedelta(days=6)
        if desde > hasta:
            raise ErrorNegocio(400, "La fecha inicial no puede ser posterior a la final")
        if (hasta - desde).days + 1 > MAX_DIAS_HISTORIAL:
            raise ErrorNegocio(400, "Consulta máximo 31 días")
        filas = Recorrido.historial(bd, datetime.combine(desde, datetime.min.time()),
                                    datetime.combine(hasta + timedelta(days=1), datetime.min.time()), id_ruta, id_conductor)
        recorridos = [{**f, "duracion_min": int(f["duracion_min"]), "velocidad_promedio": f["velocidad_promedio"] and float(f["velocidad_promedio"])}
                      for f in filas]
        resp = {"desde": desde, "hasta": hasta, "total": len(recorridos),
                "horas_totales": round(sum(r["duracion_min"] for r in recorridos if r["estado"] == "FINALIZADO") / 60, 1),
                "recorridos": recorridos}
        if not recorridos:
            resp["mensaje"] = "No hay recorridos con esos filtros"
        return resp
