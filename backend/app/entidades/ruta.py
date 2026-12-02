class Ruta:
    @staticmethod
    def listar_activas(bd):
        return bd.consultar("SELECT id_ruta, codigo, nombre, origen, destino FROM ruta WHERE estado = 'Activa' ORDER BY codigo")

    @staticmethod
    def consultar(bd, id_ruta: int):
        return bd.consultar_uno(
            """SELECT id_ruta, codigo, nombre, origen, destino, estado, velocidad_historica_kmh,
                      ST_AsGeoJSON(trazado)::json AS trazado
               FROM ruta WHERE id_ruta = %s""", (id_ruta,))

    # ---------------- Módulo 05: administración de rutas ----------------
    @staticmethod
    def existe_codigo(bd, codigo: str) -> bool:
        return bd.consultar_uno("SELECT 1 AS x FROM ruta WHERE codigo = %s", (codigo,)) is not None

    @staticmethod
    def crear(bd, codigo, nombre, origen, destino, tarifa, velocidad) -> int:
        """RN-501: la ruta nueva queda Inactiva hasta tener al menos 2 paraderos."""
        return bd.consultar_uno(
            """INSERT INTO ruta (codigo, nombre, origen, destino, tarifa, velocidad_historica_kmh, estado)
               VALUES (%s, %s, %s, %s, %s, %s, 'Inactiva') RETURNING id_ruta""",
            (codigo, nombre, origen, destino, tarifa, velocidad))["id_ruta"]

    @staticmethod
    def actualizar(bd, id_ruta, campos: dict):
        if campos:
            sets = ", ".join(f"{k} = %({k})s" for k in campos)
            bd.ejecutar(f"UPDATE ruta SET {sets} WHERE id_ruta = %(id)s", {**campos, "id": id_ruta})

    @staticmethod
    def eliminar(bd, id_ruta):
        bd.ejecutar("DELETE FROM ruta WHERE id_ruta = %s", (id_ruta,))

    @staticmethod
    def resumen_admin(bd, id_ruta=None):
        filtro = "WHERE r.id_ruta = %(id)s" if id_ruta else ""
        return bd.consultar(
            f"""SELECT r.id_ruta, r.codigo, r.nombre, r.origen, r.destino, r.tarifa, r.velocidad_historica_kmh, r.estado,
                       (SELECT count(*) FROM ruta_paradero rp WHERE rp.id_ruta = r.id_ruta) AS paraderos,
                       (SELECT count(*) FROM recorrido re WHERE re.id_ruta = r.id_ruta AND re.id_estado IN (1, 2)) AS recorridos,
                       (SELECT count(*) FROM recorrido re WHERE re.id_ruta = r.id_ruta AND re.id_estado = 1) AS en_curso
                FROM ruta r {filtro} ORDER BY r.codigo""", {"id": id_ruta})

    @staticmethod
    def recalcular_trazado(bd, id_ruta):
        """RN-503: el trazado une los paraderos en orden y cada paradero guarda su kilómetro desde el inicio."""
        bd.ejecutar(
            """UPDATE ruta r SET trazado = sub.linea FROM (
                 SELECT ST_MakeLine(p.posicion::geometry ORDER BY rp.orden)::geography AS linea, count(*) AS n
                 FROM ruta_paradero rp JOIN paradero p USING (id_paradero) WHERE rp.id_ruta = %(id)s) sub
               WHERE r.id_ruta = %(id)s AND sub.n >= 2""", {"id": id_ruta})
        bd.ejecutar(
            """UPDATE ruta_paradero rp SET km_desde_inicio = round((ST_LineLocatePoint(r.trazado::geometry, p.posicion::geometry)
                                                                   * ST_Length(r.trazado) / 1000)::numeric, 2)
               FROM ruta r, paradero p
               WHERE rp.id_ruta = %(id)s AND r.id_ruta = rp.id_ruta AND p.id_paradero = rp.id_paradero AND r.trazado IS NOT NULL""",
            {"id": id_ruta})
