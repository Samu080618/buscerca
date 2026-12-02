-- BusCerca — Módulo 04 (Reporte comunitario, Sprint 4) y Módulo 05 (Gestión administrativa de rutas, Sprint 5).
-- Se ejecuta después de 01_esquema.sql y 02_modulo01.sql. Es idempotente: sirve también como migración.

-- Módulo 05: tarifa de la ruta (RN-501)
ALTER TABLE ruta ADD COLUMN IF NOT EXISTS tarifa INTEGER NOT NULL DEFAULT 0 CHECK (tarifa BETWEEN 0 AND 20000);

-- Módulo 04: reportes de los pasajeros (HU-0401, HU-0402 y HU-0403)
CREATE TABLE IF NOT EXISTS reporte_comunitario (
  id_reporte     SERIAL PRIMARY KEY,
  id_usuario     INTEGER NOT NULL REFERENCES usuario(id_usuario) ON DELETE CASCADE,
  id_ruta        INTEGER NOT NULL REFERENCES ruta(id_ruta) ON DELETE CASCADE,
  id_recorrido   INTEGER REFERENCES recorrido(id_recorrido) ON DELETE CASCADE,
  tipo           VARCHAR(10) NOT NULL CHECK (tipo IN ('ABORDAJE', 'ESTADO', 'ALERTA')),
  categoria      VARCHAR(30),
  comentario     VARCHAR(200),
  foto           BYTEA,
  latitud        NUMERIC(9,6),
  longitud       NUMERIC(9,6),
  posicion       GEOGRAPHY(POINT, 4326),
  fecha_hora     TIMESTAMP NOT NULL,
  vigente_hasta  TIMESTAMP NOT NULL,
  CHECK (vigente_hasta > fecha_hora)
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_reporte_abordaje ON reporte_comunitario (id_usuario, id_recorrido) WHERE tipo = 'ABORDAJE';  -- RN-401
CREATE INDEX IF NOT EXISTS ix_reporte_ruta_vigencia ON reporte_comunitario (id_ruta, vigente_hasta DESC);

-- Módulo 04: calificación de la precisión de un reporte (HU-0405)
CREATE TABLE IF NOT EXISTS calificacion_reporte (
  id_reporte   INTEGER NOT NULL REFERENCES reporte_comunitario(id_reporte) ON DELETE CASCADE,
  id_usuario   INTEGER NOT NULL REFERENCES usuario(id_usuario) ON DELETE CASCADE,
  precisa      BOOLEAN NOT NULL,
  fecha_hora   TIMESTAMP NOT NULL,
  PRIMARY KEY (id_reporte, id_usuario)                                 -- RN-405: un voto por pasajero
);

-- Módulo 05: asignación de conductor a vehículo (HU-0502)
CREATE TABLE IF NOT EXISTS asignacion_vehiculo (
  id_asignacion  SERIAL PRIMARY KEY,
  id_conductor   INTEGER NOT NULL REFERENCES usuario(id_usuario),
  id_vehiculo    INTEGER NOT NULL REFERENCES vehiculo(id_vehiculo),
  fecha_inicio   TIMESTAMP NOT NULL,
  fecha_fin      TIMESTAMP,
  activa         BOOLEAN NOT NULL DEFAULT TRUE,
  CHECK (fecha_fin IS NULL OR fecha_fin >= fecha_inicio)
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_asignacion_conductor ON asignacion_vehiculo (id_conductor) WHERE activa;  -- RN-502
CREATE UNIQUE INDEX IF NOT EXISTS ux_asignacion_vehiculo ON asignacion_vehiculo (id_vehiculo) WHERE activa;  -- RN-502
