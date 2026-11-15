# Centauro Bridge

## Project overview

**Centauro Bridge is a Python application for traceable market-data ingestion and reproducible research.**

**The problem:** Research data needs more than collection. It must remain identifiable, verifiable, and connected to the exact datasets and methods used in an analysis.

**The approach:** The project adapts selected components from a private Python ingestion engine, Centauro Atlas Bridge. Its documented workflow covers ingestion from Massive, persistence in MongoDB Atlas, data provenance, research cases, and descriptive analysis with saved methodology and references.

**What you can inspect:** [Architecture](docs/architecture.md) · [Engine provenance](docs/project-story.md) · [Research validation and limits](docs/cb-research-ese-001.md) · [Quick start](docs/quickstart.md)

**Scope:** This is a research application, not a trading system. The public repository includes source code and validation documentation, but not credentials, private research data, or every component of the latest locally tested beta. The dated implementation notes below retain their original scope.

## Prueba local con ESE — 8 de noviembre de 2026

La instalación local completó el recorrido con una cuenta privada, dos referencias reales de ESE (**464 observaciones**) y **seis análisis guardados**. Se comprobaron 18 métricas, 488 puntos, 19 controles de aislamiento HTTP y la reapertura tras reiniciar el servidor. El [informe CB-RESEARCH-ESE-001](docs/cb-research-ese-001.md) explica acceso, almacenamiento, ajustes, evidencias y límites; el [resumen publicable](evidence/cb-research-ese-001/summary.json) excluye credenciales y datos financieros privados.

Esta publicación documenta la instalación del PC; no incluye todo el desarrollo local anterior pendiente de publicar ni permite restaurar sus datos privados desde un clon. La autorización actual permite este commit/push documental. Los apartados siguientes conservan sus fechas y alcances históricos.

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

**319 pruebas aprobadas y 6 omitidas**, suite completa WSL/CPython 3.11.16. Ruff y formato sobre los diez Python de CB-RP-002 aprobados. Los controles globales conservan deuda de entregas anteriores; véase [validación — local reference](docs/holberton-local-references.md#l019).

Lectura autenticada real de AAPL y guardado mediante el servicio del producto, seguidos de reinicio Windows→WSL: análisis recuperado exactamente; casos, referencias, anotaciones y dos jobs conservados. No se creó otra extracción. La reapertura gráfica final y las capturas escritorio/móvil del nuevo Laboratorio permanecen pendientes por falta de una superficie de navegador controlable; no se declaran aprobadas.

## Documentación

- [Guía](docs/user-guide.md), [inicio rápido](docs/quickstart.md), [Demo Day](docs/demo-day.md).
- [Laboratorio: contratos y metodología](docs/laboratorio.md), [Expedientes](docs/expedientes.md).
- [Arquitectura](docs/architecture.md), [validación — local reference](docs/holberton-local-references.md#l019), [registro de desarrollo — local reference](docs/holberton-local-references.md#l015).
- Las ediciones anteriores completas están en `docs/history/` y conservan su atribución histórica.

## Alcance

Sin trading, broker, servicios pagos, dependencia de Pegazu ni cambios en su estado. Se conserva el motor de extracción, el lector canónico y la configuración. El ZIP excluye credenciales, SQLite privados, `.git`, `.venv` y cachés. La autorización posterior del usuario permite publicar en el repositorio Centauro-Bridge; reemplaza la restricción previa de no commit/push para esta publicación.

## Holberton School — Final Portfolio Project

All academic deliverables for the solo **Centauro Bridge** project live in this
repository. Anthony is the sole human member and holds ownership, PM,
development, SCM, QA, documentation and presentation responsibilities.
ChatGPT and Codex are AI tools, not teammates or independent reviewers.

```text
Centauro-Bridge/
├── README.md
├── docs/
│   ├── holberton-stage-status.md
│   ├── holberton-consolidation-review.md
│   ├── holberton-publication.md
│   ├── holberton-local-references.md
│   ├── history/
│   ├── stage_1/
│   ├── stage_2/
│   ├── stage_3/
│   ├── stage_4/
│   └── stage_5/
├── src/
└── tests/
```

| Stage | Deliverable |
| --- | --- |
| [Stage 1](docs/stage_1/README.md) | Five research/selection tasks and a transparent retrospective project change. |
| [Stage 2](docs/stage_2/README.md) | Original Charter preserved, scope evolution recorded, and objectives compared with evidence. |
| [Stage 3](docs/stage_3/README.md) | Historical blueprint retained with a current local React/FastAPI reconciliation and actual API/data reference. |
| [Stage 4](docs/stage_4/README.md) | Proposed sprint plan, supported development history, progress, solo reviews and current QA evidence. |
| [Stage 5](docs/stage_5/README.md) | Final report, lessons, retrospective, editable PowerPoint, speaker notes, script and demo checklist. |

Start with the [stage status and open gates](docs/holberton-stage-status.md),
[final report](docs/stage_5/FINAL_REPORT.md), or
[presentation](docs/stage_5/presentation/Centauro_Bridge_Final_Presentation.pptx).
The historical **Frost & Scoop Stock Flow** files and Git history are retained
in an independent backup. Its remote repository was already deleted under a
separate owner authorization; see the [preservation record](docs/history/holberton-stage-1-retirement.md).

HBT-CENTAUR-ALL-STAGES-001 is prepared for owner audit, not formal academic
approval. The [14-task index](docs/holberton-stage-status.md) and
[scope/evidence reconciliation](docs/holberton-consolidation-review.md) distinguish
published `58dfb964`, newer uncommitted local features, historical reports and
retained HBT-FINAL-001 tests. No application tests are rerun by this consolidation. Original charter
targets are not all achieved. The live presentation remains pending Anthony.
The owner subsequently authorized publication of the academic documentation.
See the [publication scope](docs/holberton-publication.md). The beta application
code remains local, and Stage 5 Task 3 remains PENDING.


## Beta privada: CB-WEB-002B

La beta incluye Actividad de solo lectura con permisos de trabajo independientes de los datasets. No asigna historial al iniciar sesión ni controla extracciones. Estado: implementado y validado con cuentas sintéticas; autorización histórica real y G6 pendientes.

Documentación actual: [informe — local reference](docs/holberton-local-references.md#l011), [API — local reference](docs/holberton-local-references.md#l010), [uso y migración — local reference](docs/holberton-local-references.md#l013), [privacidad y persistencia — local reference](docs/holberton-local-references.md#l012), [validación — local reference](docs/holberton-local-references.md#l014).


## CB-PLAN-001 + CB-AI-001

Suscripciones muestra Próximamente, sin cobros. El expediente guardado incorpora un asistente contextual y vista previa local con evidencia/cálculos Python. La IA externa queda apagada por defecto y pendiente de presupuesto/credencial/evaluación; no se simula en el producto. [Uso y arquitectura — local reference](docs/holberton-local-references.md#l001), [privacidad y límites — local reference](docs/holberton-local-references.md#l002), [validación — local reference](docs/holberton-local-references.md#l003), [suscripciones — local reference](docs/holberton-local-references.md#l018). El lanzador Windows existente sirve la beta en 8530. Sin nueva asignación histórica.
