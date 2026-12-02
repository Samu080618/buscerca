"""Servicios REST del Módulo 05: Gestión administrativa de rutas (Sprint 5). Todos exigen rol ADMINISTRADOR (RN-506)."""
from datetime import date

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.control.control_administracion import ControlAsignacion, ControlHistorial, ControlParaderos, ControlRutas
from app.control.control_sesion import requiere_rol
from app.datos.conexion_bd import obtener_bd

router = APIRouter(prefix="/api/admin", tags=["Módulo 05 — Administración"])
admin = requiere_rol("ADMINISTRADOR")


class NuevaRuta(BaseModel):
    codigo: str | None = None
    nombre: str | None = None
    origen: str | None = None
    destino: str | None = None
    tarifa: int | None = None
    velocidad_historica_kmh: float | None = None


class CambiosRuta(BaseModel):
    nombre: str | None = None
    origen: str | None = None
    destino: str | None = None
    tarifa: int | None = None
    velocidad_historica_kmh: float | None = None
    estado: str | None = None


class NuevoParadero(BaseModel):
    nombre: str | None = None
    vereda: str | None = None
    municipio: str | None = None
    latitud: float | None = None
    longitud: float | None = None
    orden: int | None = None


class NuevaAsignacion(BaseModel):
    id_conductor: int | None = None
    id_vehiculo: int | None = None


@router.get("/rutas")
def listar_rutas(u=Depends(admin), bd=Depends(obtener_bd)):
    return ControlRutas.listar(bd)


@router.post("/rutas", status_code=201)
def crear_ruta(r: NuevaRuta, u=Depends(admin), bd=Depends(obtener_bd)):
    return ControlRutas.crear_ruta(bd, r.codigo, r.nombre, r.origen, r.destino, r.tarifa, r.velocidad_historica_kmh)


@router.get("/rutas/{id_ruta}")
def consultar_ruta(id_ruta: int, u=Depends(admin), bd=Depends(obtener_bd)):
    return ControlRutas.consultar(bd, id_ruta)


@router.patch("/rutas/{id_ruta}")
def modificar_ruta(id_ruta: int, c: CambiosRuta, u=Depends(admin), bd=Depends(obtener_bd)):
    return ControlRutas.modificar_ruta(bd, id_ruta, c.model_dump(exclude_none=True))


@router.delete("/rutas/{id_ruta}")
def eliminar_ruta(id_ruta: int, u=Depends(admin), bd=Depends(obtener_bd)):
    return ControlRutas.eliminar_ruta(bd, id_ruta)


@router.post("/rutas/{id_ruta}/paraderos", status_code=201)
def registrar_paradero(id_ruta: int, p: NuevoParadero, u=Depends(admin), bd=Depends(obtener_bd)):
    return ControlParaderos.registrar_paradero(bd, id_ruta, p.nombre, p.vereda, p.municipio, p.latitud, p.longitud, p.orden)


@router.get("/asignaciones")
def asignaciones(u=Depends(admin), bd=Depends(obtener_bd)):
    return ControlAsignacion.listar(bd)


@router.post("/asignaciones", status_code=201)
def asignar(a: NuevaAsignacion, u=Depends(admin), bd=Depends(obtener_bd)):
    return ControlAsignacion.asignar(bd, a.id_conductor, a.id_vehiculo)


@router.delete("/asignaciones/{id_asignacion}")
def liberar(id_asignacion: int, u=Depends(admin), bd=Depends(obtener_bd)):
    return ControlAsignacion.liberar(bd, id_asignacion)


@router.get("/historial")
def historial(desde: date | None = None, hasta: date | None = None, ruta: int | None = None, conductor: int | None = None,
              u=Depends(admin), bd=Depends(obtener_bd)):
    return ControlHistorial.consultar_historial(bd, desde, hasta, ruta, conductor)
