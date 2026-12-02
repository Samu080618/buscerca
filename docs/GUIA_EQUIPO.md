# Guía para subir BusCerca al repositorio entre los tres

La idea es que el historial de GitHub muestre el trabajo real de cada integrante: **cada uno sube, desde su
propia cuenta y su propio computador, los archivos de las historias que tiene asignadas en el Sprint planning**,
en una rama por historia y con un *pull request* que revisa otro integrante. Antes de subir su parte, cada uno
debe abrirla, ejecutarla y entenderla: en la sustentación el docente puede preguntar a cualquiera por su código.

## 0. Preparación (una sola vez)

1. **Quien cree el repositorio** (por ejemplo, el Product Owner) crea en GitHub el repositorio `buscerca`
   (público o privado con acceso para el docente) **sin** README, y en *Settings > Collaborators* invita a los otros dos.
2. Cada integrante instala Git y configura **su propio** nombre y correo de GitHub:

```bash
git config --global user.name  "Nombre Apellido"
git config --global user.email "el-correo-de-su-cuenta-de-github@ejemplo.com"
```

3. Cada integrante clona el repositorio y descomprime `buscerca-app.zip` **en otra carpeta** (de ahí copiará solo sus archivos):

```bash
git clone https://github.com/<usuario>/buscerca.git
```

## 1. Flujo de cada historia

```bash
git checkout main && git pull                       # traer lo último
git checkout -b feature/HU-0201-iniciar-recorrido   # una rama por historia
# copiar SOLO los archivos de la historia (tabla de abajo) desde la carpeta del zip
git add <archivos>
git commit -m "HU-0201: iniciar recorrido (CU-201) — UIIniciarRecorrido y ControlRecorrido"
git push -u origin feature/HU-0201-iniciar-recorrido
```

En GitHub: **New pull request**, título con la HU, y asignar como revisor a otro integrante. El revisor lee el código,
deja al menos un comentario o aprobación y hace *Merge*. Así quedan commits, PR y revisiones de los tres.

Mensajes de commit: empezar con la HU o la tarea (`HU-0304: cálculo del ETA (RN-308, RN-309)`,
`T-28: casos de prueba CP-0304-01 a CP-0304-05`). Si algo falla al probar, el arreglo va en un commit aparte
(`Corrige D-04: ...`), que coincide con el registro de defectos del documento.

## 2. Reparto de archivos según el Sprint planning

Orden sugerido de subida: primero la base (paso A), luego el Sprint 2 (B) y después el Sprint 3 (C).
Cada fila es un PR. Las rutas son relativas a la raíz del repositorio.

### A. Base del proyecto

| Responsable | Rama | Archivos |
|---|---|---|
| Karol Balderrama | `feature/base-datos` | `README.md`, `.gitignore`, `database/01_esquema.sql`, `backend/seed.py`, `docs/` |
| Faiber Ariza | `feature/base-api` | `backend/requirements.txt`, `backend/pytest.ini`, `backend/.env.example`, `backend/app/__init__.py`, `backend/app/config.py`, `backend/app/reloj.py`, `backend/app/errores.py`, `backend/app/main.py`, `backend/app/datos/`, `backend/app/control/__init__.py`, `backend/app/control/control_sesion.py`, `backend/app/api/__init__.py`, `backend/app/api/sesion.py`, `backend/app/entidades/__init__.py`, `backend/tests/conftest.py` |
| Faiber Ariza | `feature/base-android` | `app-android/` excepto `app/src/main/java` y `app/src/test` (Gradle, manifiesto y recursos), `app-android/app/src/main/java/co/buscerca/app/presentacion/Ui.kt`, `PantallaBase.kt`, `UIIniciarSesion.kt` |
| Karol Balderrama | `feature/base-cliente-api` | `app-android/app/src/main/java/co/buscerca/app/datos/Modelos.kt`, `ApiBusCerca.kt`, `ClienteApi.kt`, `Sesion.kt`, `dominio/Reglas.kt` |

### B. Sprint 2 — Módulo 02: Panel del Conductor

| HU | Responsable | Archivos |
|---|---|---|
| HU-0201 Iniciar recorrido | Samuel Rodríguez | `backend/app/entidades/usuario.py`, `ruta.py`, `vehiculo.py`, `recorrido.py`, `backend/app/control/control_recorrido.py`, `app-android/.../presentacion/conductor/UIIniciarRecorrido.kt` |
| HU-0202 Transmitir GPS | Samuel Rodríguez | `backend/app/entidades/ubicacion.py`, `backend/app/control/control_ubicacion.py`, `app-android/.../presentacion/conductor/ServicioGPS.kt`, `datos/AlmacenLocal.kt`, `dominio/Sincronizador.kt`, `app/src/test/.../SincronizadorTest.kt`, `backend/simulador.py` |
| HU-0203 Velocidad promedio | Faiber Ariza | `app-android/.../presentacion/conductor/UIRecorridoEnCurso.kt`, `backend/app/api/conductor.py` |
| HU-0204 Reportar novedad | Karol Balderrama | `backend/app/entidades/novedad.py`, `backend/app/control/control_novedad.py`, `app-android/.../presentacion/conductor/UIReportarNovedad.kt`, `app/src/test/.../ReglasTest.kt` |
| HU-0205 Finalizar recorrido + pruebas del sprint | Faiber Ariza | `backend/tests/test_sprint2.py` |

### C. Sprint 3 — Módulo 03: Panel del Pasajero

| HU | Responsable | Archivos |
|---|---|---|
| HU-0301 Buscar rutas | Faiber Ariza | `backend/app/control/control_busqueda.py`, `backend/app/api/pasajero.py`, `app-android/.../presentacion/pasajero/UIBuscarRutas.kt`, `pasajero/Comun.kt` |
| HU-0302 Bus en el mapa | Samuel Rodríguez | `backend/app/control/control_mapa.py`, `app-android/.../presentacion/pasajero/UIMapaRuta.kt` |
| HU-0303 Datos del vehículo | Karol Balderrama | `app-android/.../presentacion/pasajero/UIDetalleVehiculo.kt` |
| HU-0304 Tiempo de llegada | Samuel Rodríguez | `backend/app/control/control_llegada.py`, `app-android/.../presentacion/pasajero/UIParadero.kt` |
| HU-0305 Favoritos + pruebas del sprint | Karol Balderrama | `backend/app/entidades/paradero.py`, `favorito.py`, `backend/app/control/control_favoritos.py`, `app-android/.../presentacion/pasajero/UIFavoritos.kt`, `backend/tests/test_sprint3.py` |

`app-android/...` abrevia `app-android/app/src/main/java/co/buscerca/app`.

Algunos archivos dependen de otros (por ejemplo, `api/conductor.py` usa los controles de HU-0201 y HU-0202).
Si un PR se fusiona antes que su dependencia, el proyecto no compilará hasta que llegue la otra parte; por eso
conviene respetar el orden A → B → C y fusionar cada PR antes de abrir el siguiente.

## 3. Al terminar

1. Todos hacen `git pull` en `main` y comprueban que la API arranca y que `python -m pytest` pasa (44 casos).
2. Se crean las etiquetas de entrega: `git tag sprint-2` y `git tag sprint-3` sobre los commits correspondientes y `git push --tags`.
3. En el documento del parcial (secciones 9.6.4 y 10.6.4) se pega el enlace del repositorio.
