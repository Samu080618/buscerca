class Vehiculo:
    @staticmethod
    def listar_disponibles(bd):
        """Vehículos que no están en un recorrido EN CURSO."""
        return bd.consultar(
            """SELECT v.id_vehiculo, v.placa, v.numero_interno, v.tipo FROM vehiculo v
               WHERE NOT EXISTS (SELECT 1 FROM recorrido r WHERE r.id_vehiculo = v.id_vehiculo AND r.id_estado = 1)
               ORDER BY v.numero_interno""")

    @staticmethod
    def consultar(bd, id_vehiculo: int):
        return bd.consultar_uno("SELECT * FROM vehiculo WHERE id_vehiculo = %s", (id_vehiculo,))

    @staticmethod
    def listar_con_asignacion(bd):
        """Módulo 05 (HU-0502): todos los vehículos con su conductor asignado y si están en un recorrido EN CURSO."""
        return bd.consultar(
            """SELECT v.id_vehiculo, v.placa, v.numero_interno, v.tipo, v.empresa, u.nombre AS conductor_asignado,
                      EXISTS (SELECT 1 FROM recorrido r WHERE r.id_vehiculo = v.id_vehiculo AND r.id_estado = 1) AS en_curso
               FROM vehiculo v LEFT JOIN asignacion_vehiculo a ON a.id_vehiculo = v.id_vehiculo AND a.activa
               LEFT JOIN usuario u ON u.id_usuario = a.id_conductor ORDER BY v.numero_interno""")

    @staticmethod
    def en_curso(bd, id_vehiculo) -> bool:
        return bd.consultar_uno("SELECT 1 AS x FROM recorrido WHERE id_vehiculo = %s AND id_estado = 1", (id_vehiculo,)) is not None
