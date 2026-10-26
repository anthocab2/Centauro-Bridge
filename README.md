# Centauro Bridge

Aplicación local para extraer datos de Massive, almacenarlos en MongoDB Atlas, verificar su procedencia, explorar sus barras y conservar investigaciones reproducibles.

## Laboratorio — CB-RP-002

El Laboratorio usa los Expedientes existentes para analizar de uno a cuatro datasets verificados. Calcula retornos observados, retorno acumulado, volatilidad muestral anualizada, drawdown y curvas base 100. Cada cálculo conserva sus referencias, metodología, fingerprint y una identidad de ejecución independiente. Los análisis guardados sobreviven al reinicio y se presentan como históricos hasta revalidarlos.

La demo de dos series está rotulada **DATOS SINTÉTICOS** y no se guarda en expedientes reales. El AAPL real del MVP tiene una sola barra: sus métricas de evolución son **No calculable**, no cero.

## Abrir en este PC

Use **Centauro Bridge** en el escritorio o `Iniciar-Centauro-Bridge.cmd`. El lanzador Windows → Ubuntu-24.04/WSL conserva la `.venv` Linux y abre http://127.0.0.1:8504/. No ejecute `uv sync` desde Windows sobre esa `.venv`.

Active privadamente el perfil existente en Conexiones para consultar Atlas. Los secretos no se guardan por la UI. Tras reiniciar, los expedientes, notas y análisis siguen disponibles; una lectura nueva requiere reactivar el perfil. El estado está en `%LOCALAPPDATA%/CentauroBridge`, con `research.sqlite3` separado de `jobs.sqlite3`. No sustituya esos archivos con el ZIP de código.

## Recorrido

1. Mis datos: verificar, explorar registros exactos y consultar procedencia.
2. Expedientes: crear una pregunta, guardar notas y vincular hasta cuatro datasets verificados.
3. Abrir Laboratorio: seleccionar referencias y fechas; **Calcular análisis** hace lecturas canónicas nuevas.
4. Revisar métricas, cantidades de observaciones, gráfico, tabla y metodología; descargar JSON/CSV.
5. **Guardar análisis** conserva esa ejecución. El historial puede reabrirse sin perfil y exige revalidación para afirmar integridad actual.

## Validación observada

**319 pruebas aprobadas y 6 omitidas**, suite completa WSL/CPython 3.11.16. Ruff y formato sobre los diez Python de CB-RP-002 aprobados. Los controles globales conservan deuda de entregas anteriores; véase [validación](docs/validation.md).

Lectura autenticada real de AAPL y guardado mediante el servicio del producto, seguidos de reinicio Windows→WSL: análisis recuperado exactamente; casos, referencias, anotaciones y dos jobs conservados. No se creó otra extracción. La reapertura gráfica final y las capturas escritorio/móvil del nuevo Laboratorio permanecen pendientes por falta de una superficie de navegador controlable; no se declaran aprobadas.

## Documentación

- [Guía](docs/user-guide.md), [inicio rápido](docs/quickstart.md), [Demo Day](docs/demo-day.md).
- [Laboratorio: contratos y metodología](docs/laboratorio.md), [Expedientes](docs/expedientes.md).
- [Arquitectura](docs/architecture.md), [validación](docs/validation.md), [registro de desarrollo](docs/development-log.md).
- Las ediciones anteriores completas están en `docs/history/` y conservan su atribución histórica.

## Alcance

Sin trading, broker, servicios pagos, dependencia de Pegazu ni cambios en su estado. Se conserva el motor de extracción, el lector canónico y la configuración. El ZIP excluye credenciales, SQLite privados, `.git`, `.venv` y cachés. La autorización posterior del usuario permite publicar en el repositorio Centauro-Bridge; reemplaza la restricción previa de no commit/push para esta publicación.

## Project Charter — Stage 2

La entrega de planificación de Holberton está en
[docs/stage_2](docs/stage_2/README.md). Incluye el
[Project Charter completo en inglés](docs/stage_2/PROJECT_CHARTER.md), con
objetivos SMART, roles, alcance, riesgos y cronograma, y la
[respuesta de la tarea 0](docs/stage_2/0-project_objectives.md).
El cronograma es una propuesta pendiente de revisión con el equipo y el mentor.

## Technical Documentation — Stage 3

La entrega de Stage 3 está en [docs/stage_3](docs/stage_3/README.md):
[documentación técnica completa en inglés](docs/stage_3/TECHNICAL_DOCUMENTATION.md),
[historias MoSCoW y mockups de la tarea 0](docs/stage_3/0-user_stories_and_mockups.md),
arquitectura, clases, datos, secuencias, contratos de API y planes de SCM/QA.
Los mockups usan valores sintéticos; la validación real de servicios sigue pendiente.
