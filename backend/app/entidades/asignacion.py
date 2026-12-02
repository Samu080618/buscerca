"""Entidad del Módulo 05: AsignacionVehiculo (HU-0502)."""


class AsignacionVehiculo:
    @staticmethod
    def activa_de_conductor(bd, id_conductor):
        return bd.consultar_uno(
            """SELECT a.id_asignacion, a.id_vehiculo, v.numero_interno, v.placa FROM asignacion_vehiculo a
               JOIN vehiculo v USING (id_vehiculo) WHERE a.id_conductor = %s AND a.activa""", (id_conductor,))

    @staticmethod
    def activa_de_vehiculo(bd, id_vehiculo):
        return bd.consultar_uno(
            """SELECT a.id_asignacion, a.id_conductor, u.nombre FROM asignacion_vehiculo a
               JOIN usuario u ON u.id_usuario = a.id_conductor WHERE a.id_vehiculo = %s AND a.activa""", (id_vehiculo,))

    @staticmethod
    def cerrar(bd, id_asignacion, fecha):
        bd.ejecutar("UPDATE asignacion_vehiculo SET activa = FALSE, fecha_fin = %s WHERE id_asignacion = %s", (fecha, id_asignacion))

    @staticmethod
    def crear(bd, id_conductor, id_vehiculo, fecha) -> int:
        return bd.consultar_uno(
            "INSERT INTO asignacion_vehiculo (id_conductor, id_vehiculo, fecha_inicio) VALUES (%s, %s, %s) RETURNING id_asignacion",
            (id_conductor, id_vehiculo, fecha))["id_asignacion"]

    @staticmethod
    def consultar(bd, id_asignacion):
        return bd.consultar_uno("SELECT * FROM asignacion_vehiculo WHERE id_asignacion = %s", (id_asignacion,))

    @staticmethod
    def listar_activas(bd):
        return bd.consultar(
            """SELECT a.id_asignacion, a.id_conductor, u.nombre AS conductor, a.id_vehiculo, v.numero_interno, v.placa, v.tipo, a.fecha_inicio
               FROM asignacion_vehiculo a JOIN usuario u ON u.id_usuario = a.id_conductor JOIN vehiculo v ON v.id_vehiculo = a.id_vehiculo
               WHERE a.activa ORDER BY v.numero_interno""")
