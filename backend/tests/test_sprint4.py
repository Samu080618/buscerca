"""Casos de prueba del Sprint 4 — Módulo 04: Reporte comunitario (HU-0401 a HU-0405).
Reloj fijo: jueves 03/12/2026 07:00. El bus 014 va en curso por la R-07 y su última posición es de hace 5 s."""
import base64
from datetime import datetime, timedelta

from app import reloj
import seed

RELOJ = datetime(2026, 12, 3, 7, 0, 0)
PASAJERA, PASAJERO2 = "pasajera@buscerca.co", "pasajero2@buscerca.co"
JORGE = "jorge.ramirez@buscerca.co"
JPG = b"\xff\xd8\xff\xe0" + b"\x00" * 2000          # imagen JPG mínima de prueba (2 KB)


def bus014(bd, datos, km=6.0, hace=timedelta(seconds=5)):
    rec = bd.consultar_uno("INSERT INTO recorrido (id_usuario, id_vehiculo, id_ruta, id_estado, fecha_inicio) VALUES (%s, %s, %s, 1, %s) RETURNING id_recorrido",
                           (datos["usuario"][JORGE], datos["vehiculo"]["014"], datos["ruta"]["R-07"], RELOJ - timedelta(minutes=20)))["id_recorrido"]
    seed.poner_bus(bd, rec, km, 30, RELOJ - hace)
    bd.confirmar()
    pos = bd.consultar_uno("SELECT latitud, longitud FROM ubicacion WHERE id_recorrido = %s", (rec,))
    return rec, float(pos["latitud"]), float(pos["longitud"])


def abordar(api, h, rec, lat, lon):
    return api.post(f"/api/recorridos/{rec}/abordaje", headers=h, json={"latitud": lat, "longitud": lon})


def nuevo_pasajero(api, sesion, n):
    correo = f"vecino{n}@correo.co"
    api.post("/api/auth/registro", json={"nombre": f"Vecino {n} Cogua", "correo": correo, "contrasena": seed.CLAVE, "rol": "PASAJERO"})
    return sesion(correo)


# ---------------- HU-0401 Confirmar la ubicación del bus al abordarlo ----------------
def test_CP_0401_01_confirma_abordaje_dentro_de_150_m(api, datos, sesion, bd):
    """CA1 (RN-401): la pasajera a 40 m del bus 014 confirma que va en él; queda 1 confirmación en el bus."""
    rec, lat, lon = bus014(bd, datos)
    r = abordar(api, sesion(PASAJERA), rec, lat + 0.00036, lon)       # ~40 m al norte
    assert r.status_code == 201, r.text
    assert r.json()["mensaje"] == "Abordaje confirmado" and r.json()["confirmaciones"] == 1 and r.json()["distancia_m"] <= 150


def test_CP_0401_02_lejos_o_sin_senal_no_confirma(api, datos, sesion, bd):
    """CA2 (RN-401): a 1 km del bus se rechaza con la distancia; si el bus lleva 3 min sin señal también se rechaza."""
    rec, lat, lon = bus014(bd, datos)
    r = abordar(api, sesion(PASAJERA), rec, lat + 0.009, lon)
    assert r.status_code == 409 and r.json()["detail"].startswith("Estás a ") and "Confirma cuando estés dentro" in r.json()["detail"]
    reloj.fijar(RELOJ + timedelta(minutes=3))
    r = abordar(api, sesion(PASAJERA), rec, lat, lon)
    assert r.status_code == 409 and r.json()["detail"] == "El bus no tiene señal en este momento; intenta en un momento"
    assert bd.consultar_uno("SELECT count(*) AS n FROM reporte_comunitario")["n"] == 0


def test_CP_0401_03_no_repite_ni_confirma_recorrido_terminado(api, datos, sesion, bd):
    """CA3: la segunda confirmación del mismo bus se rechaza (409) y un recorrido finalizado responde 410."""
    rec, lat, lon = bus014(bd, datos)
    h = sesion(PASAJERA)
    assert abordar(api, h, rec, lat, lon).status_code == 201
    r = abordar(api, h, rec, lat, lon)
    assert r.status_code == 409 and r.json()["detail"] == "Ya confirmaste que vas en este bus"
    api.patch(f"/api/recorridos/{rec}/finalizar", headers=sesion(JORGE))
    r = abordar(api, sesion(PASAJERO2), rec, lat, lon)
    assert r.status_code == 410 and r.json()["detail"] == "Este recorrido ya terminó"


# ---------------- HU-0402 Compartir una foto o el estado del bus ----------------
def test_CP_0402_01_comparte_estado_con_foto(api, datos, sesion, bd):
    """CA1 (RN-402): con el abordaje confirmado, comparte "Lleno de pie" con una foto JPG; la foto se puede descargar."""
    rec, lat, lon = bus014(bd, datos)
    h = sesion(PASAJERA)
    abordar(api, h, rec, lat, lon)
    r = api.post(f"/api/recorridos/{rec}/estado", headers=h,
                 json={"estado": "Lleno de pie", "comentario": "Van 10 personas de pie", "foto_base64": base64.b64encode(JPG).decode()})
    assert r.status_code == 201 and r.json()["tiene_foto"] is True
    f = api.get(f"/api/reportes/{r.json()['id_reporte']}/foto", headers=h)
    assert f.status_code == 200 and f.headers["content-type"] == "image/jpeg" and f.content == JPG


def test_CP_0402_02_sin_abordaje_no_comparte(api, datos, sesion, bd):
    """CA2 (RN-402): quien no confirmó que va en el bus no puede compartir su estado (403)."""
    rec, _, _ = bus014(bd, datos)
    r = api.post(f"/api/recorridos/{rec}/estado", headers=sesion(PASAJERO2), json={"estado": "Con puestos libres"})
    assert r.status_code == 403 and r.json()["detail"] == "Primero confirma que vas en este bus"


def test_CP_0402_03_valida_estado_y_foto(api, datos, sesion, bd):
    """CA3 (RN-402): estado fuera de la lista, archivo que no es JPG o foto de más de 1 MB se rechazan con 400."""
    rec, lat, lon = bus014(bd, datos)
    h = sesion(PASAJERA)
    abordar(api, h, rec, lat, lon)
    url = f"/api/recorridos/{rec}/estado"
    assert api.post(url, headers=h, json={"estado": "Vacío"}).json()["detail"] == "Elige el estado del bus"
    png = base64.b64encode(b"\x89PNG" + b"\x00" * 100).decode()
    assert api.post(url, headers=h, json={"estado": "Lleno de pie", "foto_base64": png}).json()["detail"] == "La foto debe ser JPG"
    grande = base64.b64encode(b"\xff\xd8\xff" + b"\x00" * (1024 * 1024)).decode()
    assert api.post(url, headers=h, json={"estado": "Lleno de pie", "foto_base64": grande}).json()["detail"] == "La foto supera 1 MB"


# ---------------- HU-0403 Alertar sobre una demora, desvío o novedad ----------------
def test_CP_0403_01_envia_alerta_de_via_bloqueada(api, datos, sesion, bd):
    """CA1 (RN-403): la alerta "Vía bloqueada" en la R-07 se guarda con vigencia de 60 minutos y la ven los demás."""
    h = sesion(PASAJERA)
    r = api.post(f"/api/rutas/{datos['ruta']['R-07']}/alertas", headers=h, json={"tipo": "Vía bloqueada", "comentario": "Derrumbe en Barandillas"})
    assert r.status_code == 201 and r.json()["mensaje"] == "Alerta enviada a los pasajeros de la ruta R-07"
    rep = bd.consultar_uno("SELECT categoria, vigente_hasta FROM reporte_comunitario WHERE id_reporte = %s", (r.json()["id_reporte"],))
    assert rep["categoria"] == "Vía bloqueada" and rep["vigente_hasta"] == RELOJ + timedelta(minutes=60)


def test_CP_0403_02_valida_tipo_y_comentario(api, datos, sesion, bd):
    """CA2 (RN-403): sin tipo, tipo "Otro" sin comentario o comentario de más de 200 caracteres se rechazan."""
    h, url = sesion(PASAJERA), f"/api/rutas/{datos['ruta']['R-07']}/alertas"
    assert api.post(url, headers=h, json={}).json()["detail"] == "Elige el tipo de alerta"
    assert api.post(url, headers=h, json={"tipo": "Otro"}).json()["detail"] == "Describe la novedad en el comentario"
    assert api.post(url, headers=h, json={"tipo": "Demora", "comentario": "x" * 201}).json()["detail"] == "El comentario admite máximo 200 caracteres"


def test_CP_0403_03_limite_por_hora_y_ruta_inactiva(api, datos, sesion, bd):
    """CA3 (RN-403): la cuarta alerta en una hora responde 429 y una ruta Inactiva (R-09) no recibe alertas."""
    h, url = sesion(PASAJERA), f"/api/rutas/{datos['ruta']['R-07']}/alertas"
    for _ in range(3):
        assert api.post(url, headers=h, json={"tipo": "Demora"}).status_code == 201
    r = api.post(url, headers=h, json={"tipo": "Demora"})
    assert r.status_code == 429 and r.json()["detail"] == "Ya enviaste 3 alertas en la última hora"
    r = api.post(f"/api/rutas/{datos['ruta']['R-09']}/alertas", headers=h, json={"tipo": "Demora"})
    assert r.status_code == 400 and r.json()["detail"] == "La ruta no está disponible"


# ---------------- HU-0404 Consultar los reportes de otros pasajeros ----------------
def test_CP_0404_01_lista_reportes_y_novedades_recientes(api, datos, sesion, bd):
    """CA1 (RN-404): ve la alerta del pasajero y la novedad del conductor, del más reciente al más antiguo, con "Hace N min"."""
    rec, lat, lon = bus014(bd, datos)
    api.post(f"/api/recorridos/{rec}/novedades", headers=sesion(JORGE), json={"id_tipo_novedad": datos["tipo"]["Retraso por tráfico"], "comentario": "Trancón en la variante"})
    reloj.fijar(RELOJ + timedelta(minutes=5))
    api.post(f"/api/rutas/{datos['ruta']['R-07']}/alertas", headers=sesion(PASAJERO2), json={"tipo": "Demora", "comentario": "El 014 va lento"})
    r = api.get(f"/api/rutas/{datos['ruta']['R-07']}/reportes", headers=sesion(PASAJERA)).json()
    assert [(x["origen"], x["categoria"], x["hace"]) for x in r["reportes"]] == [("Pasajero", "Demora", "Ahora"), ("Conductor", "Retraso por tráfico", "Hace 5 min")]


def test_CP_0404_02_oculta_vencidos_e_imprecisos(api, datos, sesion, bd):
    """CA2 (RN-404 y RN-405): una alerta de hace 61 min no aparece y una con 3 votos "no es precisa" se oculta."""
    url = f"/api/rutas/{datos['ruta']['R-07']}/alertas"
    api.post(url, headers=sesion(PASAJERO2), json={"tipo": "Desvío", "comentario": "Por la vía a Tausa"})
    reloj.fijar(RELOJ + timedelta(minutes=61))
    assert api.get(f"/api/rutas/{datos['ruta']['R-07']}/reportes", headers=sesion(PASAJERA)).json()["reportes"] == []
    id_rep = api.post(url, headers=sesion(PASAJERO2), json={"tipo": "Accidente", "comentario": "Choque en Cogua"}).json()["id_reporte"]
    for n in range(3):
        api.post(f"/api/reportes/{id_rep}/calificacion", headers=nuevo_pasajero(api, sesion, n), json={"precisa": False})
    assert api.get(f"/api/rutas/{datos['ruta']['R-07']}/reportes", headers=sesion(PASAJERA)).json()["reportes"] == []


def test_CP_0404_03_sin_reportes(api, datos, sesion, bd):
    """CA3: en una ruta sin reportes recientes se muestra "No hay reportes recientes en esta ruta"."""
    r = api.get(f"/api/rutas/{datos['ruta']['R-03']}/reportes", headers=sesion(PASAJERA)).json()
    assert r["reportes"] == [] and r["mensaje"] == "No hay reportes recientes en esta ruta"


# ---------------- HU-0405 Calificar la precisión de un reporte ----------------
def _alerta(api, h, datos):
    return api.post(f"/api/rutas/{datos['ruta']['R-07']}/alertas", headers=h, json={"tipo": "Demora", "comentario": "Bus 014 retrasado"}).json()["id_reporte"]


def test_CP_0405_01_califica_reporte_de_otro(api, datos, sesion, bd):
    """CA1 (RN-405): otro pasajero marca el reporte como preciso y queda 1 voto con 100 % de precisión."""
    id_rep = _alerta(api, sesion(PASAJERO2), datos)
    r = api.post(f"/api/reportes/{id_rep}/calificacion", headers=sesion(PASAJERA), json={"precisa": True})
    assert r.status_code == 200 and (r.json()["votos_si"], r.json()["votos_no"], r.json()["precision"]) == (1, 0, 100)


def test_CP_0405_02_no_propio_y_un_voto_por_pasajero(api, datos, sesion, bd):
    """CA2 (RN-405): el autor no califica su reporte; si un pasajero vota otra vez se cambia su voto, no se suma otro."""
    h2 = sesion(PASAJERO2)
    id_rep = _alerta(api, h2, datos)
    r = api.post(f"/api/reportes/{id_rep}/calificacion", headers=h2, json={"precisa": True})
    assert r.status_code == 400 and r.json()["detail"] == "No puedes calificar tu propio reporte"
    h = sesion(PASAJERA)
    api.post(f"/api/reportes/{id_rep}/calificacion", headers=h, json={"precisa": True})
    r = api.post(f"/api/reportes/{id_rep}/calificacion", headers=h, json={"precisa": False}).json()
    assert (r["votos_si"], r["votos_no"]) == (0, 1)


def test_CP_0405_03_reporte_vencido(api, datos, sesion, bd):
    """CA3: un reporte que ya no está vigente (más de 60 min) no se puede calificar (410)."""
    id_rep = _alerta(api, sesion(PASAJERO2), datos)
    reloj.fijar(RELOJ + timedelta(minutes=61))
    r = api.post(f"/api/reportes/{id_rep}/calificacion", headers=sesion(PASAJERA), json={"precisa": True})
    assert r.status_code == 410 and r.json()["detail"] == "Este reporte ya no está vigente"
