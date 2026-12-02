"""Módulo 04: Reporte comunitario (Sprint 4).
CU-401 Confirmar abordaje, CU-402 Compartir estado del bus, CU-403 Alertar novedad en la vía,
CU-404 Consultar reportes de la ruta y CU-405 Calificar reporte (RN-401 a RN-406)."""
import base64
import os
import binascii
from datetime import timedelta

from app import reloj
from app.control.control_llegada import SENAL_GRIS
from app.entidades.novedad import Novedad
from app.entidades.recorrido import Recorrido
from app.entidades.reporte import CalificacionReporte, ReporteComunitario
from app.entidades.ruta import Ruta
from app.entidades.ubicacion import Ubicacion
from app.errores import ErrorNegocio

DISTANCIA_ABORDAJE_M = 150                     # RN-401
VIGENCIA_ABORDAJE = timedelta(hours=2)
ESTADOS_BUS = ["Con puestos libres", "Lleno de pie", "Lleno, no recoge pasajeros"]   # RN-402
VIGENCIA_ESTADO = timedelta(minutes=30)
MAX_FOTO_BYTES = 1024 * 1024
TIPOS_ALERTA = ["Demora", "Desvío", "Vía bloqueada", "Accidente", "Otro"]            # RN-403
VIGENCIA_ALERTA = timedelta(minutes=60)
MAX_ALERTAS_HORA = 3
MAX_COMENTARIO = 200
VOTOS_PARA_OCULTAR = 3                          # RN-405


def _comentario(c, obligatorio=False):
    c = (c or "").strip()
    if obligatorio and not c:
        raise ErrorNegocio(400, "Describe la novedad en el comentario")
    if len(c) > MAX_COMENTARIO:
        raise ErrorNegocio(400, "El comentario admite máximo 200 caracteres")
    return c or None


def _recorrido_en_curso(bd, id_recorrido):
    r = Recorrido.consultar(bd, id_recorrido)
    if r is None:
        raise ErrorNegocio(404, "Recorrido no encontrado")
    if r["estado"] != "EN CURSO":
        raise ErrorNegocio(410, "Este recorrido ya terminó")
    return r


def _distancia_m(bd, lat1, lon1, lat2, lon2) -> float:
    return float(bd.consultar_uno(
        "SELECT ST_Distance(ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography, ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography) AS d",
        (lon1, lat1, lon2, lat2))["d"])


def _hace(min_):
    return "Ahora" if min_ < 1 else f"Hace {int(min_)} min"


class ControlAbordaje:
    @staticmethod
    def confirmar_abordaje(bd, usuario, id_recorrido, lat, lon) -> dict:
        """CU-401 (HU-0401): el pasajero confirma que va en el bus; debe estar a máximo 150 m de la última posición (RN-401)."""
        if lat is None or lon is None:
            raise ErrorNegocio(400, "Activa la ubicación del celular para confirmar el abordaje")
        r = _recorrido_en_curso(bd, id_recorrido)
        if ReporteComunitario.existe_abordaje(bd, usuario["id"], id_recorrido):
            raise ErrorNegocio(409, "Ya confirmaste que vas en este bus")
        ahora = reloj.ahora()
        ult = Ubicacion.ultima(bd, id_recorrido)
        if ult is None or ahora - ult["fecha_hora"] > SENAL_GRIS:
            raise ErrorNegocio(409, "El bus no tiene señal en este momento; intenta en un momento")
        d = _distancia_m(bd, lat, lon, float(ult["latitud"]), float(ult["longitud"]))
        if d > DISTANCIA_ABORDAJE_M and os.environ.get("DEMO_ABORDAJE") == "1":
            # Modo demostración (clase): el bus es simulado, se toma la posición del bus como la del pasajero.
            lat, lon, d = float(ult["latitud"]), float(ult["longitud"]), 0.0
        if d > DISTANCIA_ABORDAJE_M:
            raise ErrorNegocio(409, f"Estás a {round(d)} m del bus. Confirma cuando estés dentro del vehículo")
        id_rep = ReporteComunitario.crear(bd, usuario["id"], r["id_ruta"], id_recorrido, "ABORDAJE", None, None, None,
                                          lat, lon, ahora, ahora + VIGENCIA_ABORDAJE)
        return {"id_reporte": id_rep, "mensaje": "Abordaje confirmado", "distancia_m": round(d),
                "confirmaciones": ReporteComunitario.contar_abordajes(bd, id_recorrido)}


class ControlReporte:
    @staticmethod
    def compartir_estado(bd, usuario, id_recorrido, estado, comentario, foto_base64) -> dict:
        """CU-402 (HU-0402): estado del bus y foto opcional; solo quien confirmó el abordaje (RN-402)."""
        r = _recorrido_en_curso(bd, id_recorrido)
        if not ReporteComunitario.existe_abordaje(bd, usuario["id"], id_recorrido):
            raise ErrorNegocio(403, "Primero confirma que vas en este bus")
        if estado not in ESTADOS_BUS:
            raise ErrorNegocio(400, "Elige el estado del bus")
        comentario = _comentario(comentario)
        foto = None
        if foto_base64:
            try:
                foto = base64.b64decode(foto_base64, validate=True)
            except (binascii.Error, ValueError):
                raise ErrorNegocio(400, "La foto no es válida")
            if foto[:3] != b"\xff\xd8\xff":
                raise ErrorNegocio(400, "La foto debe ser JPG")
            if len(foto) > MAX_FOTO_BYTES:
                raise ErrorNegocio(400, "La foto supera 1 MB")
        ahora = reloj.ahora()
        ult = Ubicacion.ultima(bd, id_recorrido)
        lat, lon = (float(ult["latitud"]), float(ult["longitud"])) if ult else (None, None)
        id_rep = ReporteComunitario.crear(bd, usuario["id"], r["id_ruta"], id_recorrido, "ESTADO", estado, comentario, foto,
                                          lat, lon, ahora, ahora + VIGENCIA_ESTADO)
        return {"id_reporte": id_rep, "mensaje": "Gracias, tu reporte ya lo ven los demás pasajeros", "tiene_foto": foto is not None}

    @staticmethod
    def alertar(bd, usuario, id_ruta, tipo, comentario, lat, lon) -> dict:
        """CU-403 (HU-0403): alerta de demora, desvío o novedad en la vía (RN-403)."""
        ruta = Ruta.consultar(bd, id_ruta)
        if ruta is None:
            raise ErrorNegocio(404, "Ruta no encontrada")
        if ruta["estado"] != "Activa":
            raise ErrorNegocio(400, "La ruta no está disponible")
        if tipo not in TIPOS_ALERTA:
            raise ErrorNegocio(400, "Elige el tipo de alerta")
        comentario = _comentario(comentario, obligatorio=(tipo == "Otro"))
        ahora = reloj.ahora()
        if ReporteComunitario.contar_alertas_desde(bd, usuario["id"], ahora - timedelta(hours=1)) >= MAX_ALERTAS_HORA:
            raise ErrorNegocio(429, "Ya enviaste 3 alertas en la última hora")
        id_rep = ReporteComunitario.crear(bd, usuario["id"], id_ruta, None, "ALERTA", tipo, comentario, None,
                                          lat, lon, ahora, ahora + VIGENCIA_ALERTA)
        return {"id_reporte": id_rep, "mensaje": "Alerta enviada a los pasajeros de la ruta " + ruta["codigo"]}

    @staticmethod
    def consultar_reportes(bd, usuario, id_ruta) -> dict:
        """CU-404 (HU-0404): reportes vigentes de pasajeros y novedades del conductor de la última hora (RN-404)."""
        ruta = Ruta.consultar(bd, id_ruta)
        if ruta is None:
            raise ErrorNegocio(404, "Ruta no encontrada")
        ahora = reloj.ahora()
        items = []
        for r in ReporteComunitario.vigentes_de_ruta(bd, id_ruta, ahora, usuario["id"]):
            si, no = r["votos_si"], r["votos_no"]
            if no >= VOTOS_PARA_OCULTAR and no > si:       # RN-405: reporte marcado como impreciso
                continue
            mins = (ahora - r["fecha_hora"]).total_seconds() / 60
            items.append({"id_reporte": r["id_reporte"], "origen": "Pasajero", "tipo": r["tipo"], "categoria": r["categoria"],
                          "comentario": r["comentario"], "bus": r["bus"], "hora": f"{r['fecha_hora']:%H:%M}", "hace": _hace(mins),
                          "tiene_foto": r["tiene_foto"], "votos_si": si, "votos_no": no,
                          "precision": round(100 * si / (si + no)) if si + no else None,
                          "propio": r["propio"], "mi_voto": r["mi_voto"], "fecha_hora": r["fecha_hora"]})
        for n in Novedad.de_ruta_desde(bd, id_ruta, ahora - VIGENCIA_ALERTA, ahora):
            mins = (ahora - n["fecha_hora"]).total_seconds() / 60
            items.append({"id_reporte": None, "origen": "Conductor", "tipo": "NOVEDAD", "categoria": n["tipo"], "comentario": n["comentario"],
                          "bus": n["bus"], "hora": f"{n['fecha_hora']:%H:%M}", "hace": _hace(mins), "tiene_foto": False,
                          "votos_si": 0, "votos_no": 0, "precision": None, "propio": False, "mi_voto": None, "fecha_hora": n["fecha_hora"]})
        items.sort(key=lambda x: x["fecha_hora"], reverse=True)
        abordajes = [{"bus": a["bus"], "pasajeros": a["pasajeros"], "ultima": f"{a['ultima']:%H:%M}"}
                     for a in ReporteComunitario.abordajes_por_bus(bd, id_ruta, ahora)]
        resp = {"id_ruta": id_ruta, "ruta": f"{ruta['codigo']} {ruta['nombre']}", "reportes": items, "abordajes": abordajes}
        if not items:
            resp["mensaje"] = "No hay reportes recientes en esta ruta"
        return resp

    @staticmethod
    def foto(bd, id_reporte) -> bytes:
        f = ReporteComunitario.foto(bd, id_reporte)
        if not f:
            raise ErrorNegocio(404, "El reporte no tiene foto")
        return bytes(f)


class ControlCalificacion:
    @staticmethod
    def calificar(bd, usuario, id_reporte, precisa) -> dict:
        """CU-405 (HU-0405): un voto por pasajero y reporte; no se califica el propio ni uno vencido (RN-405)."""
        if precisa is None:
            raise ErrorNegocio(400, "Indica si el reporte es preciso o no")
        r = ReporteComunitario.consultar(bd, id_reporte)
        if r is None or r["tipo"] == "ABORDAJE":
            raise ErrorNegocio(404, "Reporte no encontrado")
        ahora = reloj.ahora()
        if r["vigente_hasta"] <= ahora:
            raise ErrorNegocio(410, "Este reporte ya no está vigente")
        if r["id_usuario"] == usuario["id"]:
            raise ErrorNegocio(400, "No puedes calificar tu propio reporte")
        CalificacionReporte.guardar(bd, id_reporte, usuario["id"], bool(precisa), ahora)
        res = CalificacionReporte.resumen(bd, id_reporte)
        si, no = res["votos_si"], res["votos_no"]
        return {"id_reporte": id_reporte, "votos_si": si, "votos_no": no, "precision": round(100 * si / (si + no)),
                "oculto": no >= VOTOS_PARA_OCULTAR and no > si, "mensaje": "Gracias por calificar el reporte"}
