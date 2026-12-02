"""Servicios REST del Módulo 04: Reporte comunitario (Sprint 4)."""
from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel

from app.control.control_reporte import ESTADOS_BUS, TIPOS_ALERTA, ControlAbordaje, ControlCalificacion, ControlReporte
from app.control.control_sesion import requiere_rol, usuario_actual
from app.datos.conexion_bd import obtener_bd

router = APIRouter(prefix="/api", tags=["Módulo 04 — Reporte comunitario"])
pasajero = requiere_rol("PASAJERO")


class Posicion(BaseModel):
    latitud: float | None = None
    longitud: float | None = None


class EstadoBus(BaseModel):
    estado: str | None = None
    comentario: str | None = None
    foto_base64: str | None = None


class Alerta(BaseModel):
    tipo: str | None = None
    comentario: str | None = None
    latitud: float | None = None
    longitud: float | None = None


class Voto(BaseModel):
    precisa: bool | None = None


@router.get("/comunidad/opciones")
def opciones(u=Depends(usuario_actual)):
    return {"estados_bus": ESTADOS_BUS, "tipos_alerta": TIPOS_ALERTA}


@router.post("/recorridos/{id_recorrido}/abordaje", status_code=201)
def abordaje(id_recorrido: int, p: Posicion, u=Depends(pasajero), bd=Depends(obtener_bd)):
    return ControlAbordaje.confirmar_abordaje(bd, u, id_recorrido, p.latitud, p.longitud)


@router.post("/recorridos/{id_recorrido}/estado", status_code=201)
def estado(id_recorrido: int, e: EstadoBus, u=Depends(pasajero), bd=Depends(obtener_bd)):
    return ControlReporte.compartir_estado(bd, u, id_recorrido, e.estado, e.comentario, e.foto_base64)


@router.post("/rutas/{id_ruta}/alertas", status_code=201)
def alertar(id_ruta: int, a: Alerta, u=Depends(pasajero), bd=Depends(obtener_bd)):
    return ControlReporte.alertar(bd, u, id_ruta, a.tipo, a.comentario, a.latitud, a.longitud)


@router.get("/rutas/{id_ruta}/reportes")
def reportes(id_ruta: int, u=Depends(usuario_actual), bd=Depends(obtener_bd)):
    return ControlReporte.consultar_reportes(bd, u, id_ruta)


@router.get("/reportes/{id_reporte}/foto")
def foto(id_reporte: int, u=Depends(usuario_actual), bd=Depends(obtener_bd)):
    return Response(content=ControlReporte.foto(bd, id_reporte), media_type="image/jpeg")


@router.post("/reportes/{id_reporte}/calificacion")
def calificar(id_reporte: int, v: Voto, u=Depends(pasajero), bd=Depends(obtener_bd)):
    return ControlCalificacion.calificar(bd, u, id_reporte, v.precisa)
