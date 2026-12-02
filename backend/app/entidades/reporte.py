"""Entidades del Módulo 04: ReporteComunitario y CalificacionReporte."""

_PUNTO = "ST_SetSRID(ST_MakePoint(%(lon)s::float8, %(lat)s::float8), 4326)::geography"


class ReporteComunitario:
    @staticmethod
    def crear(bd, id_usuario, id_ruta, id_recorrido, tipo, categoria, comentario, foto, lat, lon, fecha_hora, vigente_hasta) -> int:
        return bd.consultar_uno(
            f"""INSERT INTO reporte_comunitario (id_usuario, id_ruta, id_recorrido, tipo, categoria, comentario, foto,
                                                 latitud, longitud, posicion, fecha_hora, vigente_hasta)
                VALUES (%(u)s, %(r)s, %(rec)s, %(t)s, %(c)s, %(com)s, %(foto)s, %(lat)s::float8, %(lon)s::float8,
                        CASE WHEN %(lat)s::float8 IS NULL THEN NULL ELSE {_PUNTO} END, %(f)s, %(v)s)
                RETURNING id_reporte""",
            {"u": id_usuario, "r": id_ruta, "rec": id_recorrido, "t": tipo, "c": categoria, "com": comentario, "foto": foto,
             "lat": lat, "lon": lon, "f": fecha_hora, "v": vigente_hasta})["id_reporte"]

    @staticmethod
    def existe_abordaje(bd, id_usuario, id_recorrido) -> bool:
        return bd.consultar_uno(
            "SELECT 1 AS x FROM reporte_comunitario WHERE id_usuario = %s AND id_recorrido = %s AND tipo = 'ABORDAJE'",
            (id_usuario, id_recorrido)) is not None

    @staticmethod
    def contar_abordajes(bd, id_recorrido) -> int:
        return bd.consultar_uno(
            "SELECT count(*) AS n FROM reporte_comunitario WHERE id_recorrido = %s AND tipo = 'ABORDAJE'", (id_recorrido,))["n"]

    @staticmethod
    def contar_alertas_desde(bd, id_usuario, desde) -> int:
        return bd.consultar_uno(
            "SELECT count(*) AS n FROM reporte_comunitario WHERE id_usuario = %s AND tipo = 'ALERTA' AND fecha_hora > %s",
            (id_usuario, desde))["n"]

    @staticmethod
    def consultar(bd, id_reporte):
        return bd.consultar_uno(
            """SELECT id_reporte, id_usuario, id_ruta, id_recorrido, tipo, vigente_hasta, foto IS NOT NULL AS tiene_foto
               FROM reporte_comunitario WHERE id_reporte = %s""", (id_reporte,))

    @staticmethod
    def foto(bd, id_reporte):
        f = bd.consultar_uno("SELECT foto FROM reporte_comunitario WHERE id_reporte = %s", (id_reporte,))
        return f and f["foto"]

    @staticmethod
    def vigentes_de_ruta(bd, id_ruta, ahora, id_usuario):
        """RN-404: reportes de pasajeros vigentes de la ruta, con sus votos, del más reciente al más antiguo."""
        return bd.consultar(
            """SELECT r.id_reporte, r.tipo, r.categoria, r.comentario, r.fecha_hora, r.foto IS NOT NULL AS tiene_foto,
                      v.numero_interno AS bus, (r.id_usuario = %(u)s) AS propio,
                      count(c.*) FILTER (WHERE c.precisa) AS votos_si, count(c.*) FILTER (WHERE NOT c.precisa) AS votos_no,
                      bool_or(c.precisa) FILTER (WHERE c.id_usuario = %(u)s) AS mi_voto
               FROM reporte_comunitario r
               LEFT JOIN recorrido re ON re.id_recorrido = r.id_recorrido
               LEFT JOIN vehiculo v ON v.id_vehiculo = re.id_vehiculo
               LEFT JOIN calificacion_reporte c ON c.id_reporte = r.id_reporte
               WHERE r.id_ruta = %(ruta)s AND r.tipo IN ('ESTADO', 'ALERTA') AND r.vigente_hasta > %(ahora)s AND r.fecha_hora <= %(ahora)s
               GROUP BY r.id_reporte, v.numero_interno
               ORDER BY r.fecha_hora DESC, r.id_reporte DESC LIMIT 50""",
            {"ruta": id_ruta, "ahora": ahora, "u": id_usuario})

    @staticmethod
    def abordajes_por_bus(bd, id_ruta, ahora):
        return bd.consultar(
            """SELECT v.numero_interno AS bus, count(*) AS pasajeros, max(r.fecha_hora) AS ultima
               FROM reporte_comunitario r JOIN recorrido re ON re.id_recorrido = r.id_recorrido JOIN vehiculo v ON v.id_vehiculo = re.id_vehiculo
               WHERE r.id_ruta = %s AND r.tipo = 'ABORDAJE' AND re.id_estado = 1 AND r.vigente_hasta > %s
               GROUP BY v.numero_interno ORDER BY v.numero_interno""", (id_ruta, ahora))


class CalificacionReporte:
    @staticmethod
    def guardar(bd, id_reporte, id_usuario, precisa, fecha_hora):
        bd.ejecutar(
            """INSERT INTO calificacion_reporte (id_reporte, id_usuario, precisa, fecha_hora) VALUES (%s, %s, %s, %s)
               ON CONFLICT (id_reporte, id_usuario) DO UPDATE SET precisa = EXCLUDED.precisa, fecha_hora = EXCLUDED.fecha_hora""",
            (id_reporte, id_usuario, precisa, fecha_hora))

    @staticmethod
    def resumen(bd, id_reporte):
        return bd.consultar_uno(
            """SELECT count(*) FILTER (WHERE precisa) AS votos_si, count(*) FILTER (WHERE NOT precisa) AS votos_no
               FROM calificacion_reporte WHERE id_reporte = %s""", (id_reporte,))
