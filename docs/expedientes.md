# CB-RP-001 — Contrato, API y migración de Expedientes

## Identidades y persistencia

`ResearchCase` es inmutable: `case_id` UUID hexadecimal de 32 caracteres, `schema_version=1`, título, objetivo, notas, estado `active|archived`, revisión entera positiva y fechas ISO UTC. Las referencias son una tupla ordenada de cero a cuatro `CaseDatasetRef` distintas.

La identidad de una referencia es exactamente `(destination_fingerprint, extraction_id)`, ambos hashes de 64 caracteres. No se identifica por ticker, job ni snapshot. La referencia incluye ticker, proveedor, rango, ajuste, intervalo `1day`, snapshot y tiempos de lectura/vinculación obtenidos del lector. Estos metadatos son históricos; nunca sustituyen la verificación actual.

`research.sqlite3` permanece en el directorio estable de estado junto a `jobs.sqlite3`, sin mezclar tablas. `Notebook` conserva su tabla `annotations`. CaseStore crea las tablas `research_schema`, `research_cases` y `research_case_datasets` dentro de una transacción `BEGIN IMMEDIATE`. La versión se registra en `research_schema`, sin cambiar `PRAGMA user_version`. No hay FK contra jobs: una referencia puede permanecer aunque ya no sea resoluble.

La migración v0→v1 es aditiva e idempotente. Leer una instalación sin archivo o una base con sólo annotations devuelve lista vacía sin crear tablas. Crear el primer expediente valida antes de escribir; inicializa la base y/o migra. Un esquema futuro o tablas de expedientes sin versión se rechazan, sin intentar reparaciones destructivas. Las escrituras fallidas se revierten al cerrar la conexión. Claves únicas impiden duplicados y preservan orden.

## API local

```python
from centauro_atlas_bridge.research.store import CaseStore
from centauro_atlas_bridge.research.service import CaseService
from centauro_atlas_bridge.research.models import export_case

# state_directory es el directorio existente del Coordinator.
store = CaseStore(state_directory)
case = store.create('Pregunta AAPL', 'Estudiar el conjunto disponible', 'Nota local')
case = store.update(case.case_id, case.revision,
                    title=case.title, objective=case.objective,
                    notes='Nota revisada', status='active')
saved = store.get(case.case_id)
all_cases = store.list()

# jobs_loader proviene de core.state.status, no de datos enviados por el navegador.
service = CaseService(store, jobs_loader)
case = service.link(case.case_id, case.revision,
                    destination_fingerprint, extraction_id, existing_profile)
resolution = service.resolve(destination_fingerprint, extraction_id, existing_profile)
dataset, job = service.open(destination_fingerprint, extraction_id, existing_profile)
payload = export_case(case)  # bytes UTF-8, JSON técnico estable
case = store.unlink(case.case_id, case.revision, destination_fingerprint, extraction_id)
```

`CaseError` entrega mensajes locales; `CaseConflict` identifica una revisión antigua; `CaseUnavailable` añade estado de resolución. `CaseStore._link_verified` es una primitiva interna: los consumidores deben pasar por `CaseService.link`. El servicio obtiene metadatos del catálogo/lector, exige un `CanonicalDataset` de identidad/solicitud/proveedor coincidentes y vuelve a comprobar la revisión después de la lectura remota. Una solicitud duplicada devuelve el caso sin nueva asociación ni revisión; no afirma una nueva lectura.

El servicio no arranca workers, no llama al extractor y no escribe en Atlas. La vinculación desde Mis datos se deshabilita mientras haya un trabajador activo. Abrir desde Expedientes usa el lector existente, con sus comprobaciones de ledger, hashes, OHLCV y cambios durante lectura. Errores inesperados no publican trazas ni cuerpos del proveedor.

## Concurrencia y privacidad

Cada mutación exige `expected_revision`. La transacción serializa la comprobación y escritura; una lectura lenta antes de vincular vuelve a validar la revisión dentro de la transacción. Archivar conserva el caso; desvincular sólo borra la relación propia.

Los límites y tipos se validan en backend, no sólo con widgets. Se rechazan caracteres de control/bidi, HTML ejecutable, URLs y patrones comunes de secretos. Esto no convierte texto libre en un detector universal de secretos. La exportación elimina por construcción TODO título, objetivo y nota de autor, además de barras/configuración. SQLite local no está cifrado por este módulo: se mantiene bajo los permisos de la cuenta Windows/WSL, fuera del ZIP público.

## Resolución y vigencia

Cada apertura resuelve por la pareja exacta contra el catálogo local. Sin referencia, perfil correcto, trabajo verificado compatible o lectura canónica, no se declara integridad actual. Una falla conserva la asociación pero retira el snapshot anterior de la vista. Cambiar de expediente, perfil o sección y reabrir versión guardada limpian las verificaciones de sesión. La app no sondea Atlas continuamente.

## Validación y límites

Las pruebas de migración usan una base previa con nota/favorito y `user_version=7`: conservan el documento exacto, migran repetidamente y reabren desde un proceso Python nuevo. En este PC no existía `research.sqlite3` al comenzar; el archivo real se creó al guardar el caso de validación. Se verificó también el reinicio real desde el lanzador Windows con AAPL, sin una extracción nueva.

Fixtures cubren cuatro referencias, quinta rechazada, destinos distintos con mismo ticker, duplicados, conflictos entre sesiones y después de lectura lenta, falta/corrupción de referencia, errores sin secretos, esquema futuro, exportación estable y UI con borrador conservado. Véase [validación](validation.md) para resultados y evidencia.

MTE v2.0 aplicado como lectura dirigida del encargo/contratos, comprobación de base real y copia recuperable antes de editar, cambios acotados, contratos explícitos, pruebas dirigidas, suite completa, comprobación visual y de persistencia real, conservación auditada y entrega trazable. No se afirma revisión independiente por otros agentes.

Fuera de alcance: Laboratorio, AnalysisSpec/AnalysisRun, estadísticas, backtesting, trading, IA, nuevas fuentes, workers o servicios. No hay sincronización multiusuario ni importación de JSON. No se ha probado gran volumen de expedientes; `get` usa la lista local. Zoom nativo 200 % y movimiento reducido activado siguen pendientes.

## Laboratorio — CB-RP-002

Los expedientes existentes se usan sin copiar cotizaciones. **Abrir Laboratorio** permite analizar sus referencias y guardar ejecuciones derivadas. El esquema SQLite añade v2 mediante AnalysisStore, conservando casos, asociaciones, anotaciones y user_version. CaseStore es compatible con v1/v2; la exportación propia del expediente mantiene schema_version=1. El historial tiene identidad y revisión propias, no sustituye las notas ni las ediciones del expediente. Véase [Laboratorio](laboratorio.md).
