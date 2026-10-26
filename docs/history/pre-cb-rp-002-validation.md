# Validación — CB-RP-001 Expedientes

Entrega del 25/10/2026 en Bolivia; timestamps UTC del 26/10. Checkout aprobado en Windows, producto y suite en Ubuntu-24.04/WSL, CPython 3.11.16 y Streamlit 1.66.1. Se conservó la .venv existente. Sin commit ni push.

## Base y alcance

HEAD inicial/final `a409fa09bd30a7572801532f25f3eeabe73c67fa`, main con cambios locales extensos preservados. Manifiesto del encargo comprobado 6/6. Antes de editar se copiaron 169 archivos y se respaldó privadamente jobs. En el estado real no existía research.sqlite3: Notebook sólo definía annotations; no había Expedientes.

Implementados ResearchCase/CaseDatasetRef, migración aditiva, revisiones optimistas, creación/edición/archivo, asociaciones ordenadas de hasta cuatro referencias, resolución por destino/extracción, exportación técnica y UI Expedientes/Mis datos. **CB-RP-002 permanece pendiente.**

## Pruebas automáticas actuales

| Comando | Resultado observado |
| --- | --- |
| `.venv/bin/python -m pytest -q -ra` | **276 passed, 6 skipped in 78.28s**, salida 0 |
| `.venv/bin/python -m ruff check .` | Salida 1: F401, SIM101 y BLE001 heredados en centauro_diagnostico_tls.py |
| `.venv/bin/python -m ruff format --check .` | Salida 1: 31 archivos heredados requieren formato |
| Ruff sobre research/, cases.py, app.py y tests nuevos | Salida 0; ocho Python |
| Formato sobre ese mismo alcance | Salida 0; 8 files already formatted |
| `git diff --check` | Salida 0 |

Logs completos en `evidence/cb-rp-001/`. El wrapper midió 80.37 segundos para pytest; 78.28 es el tiempo de pytest. Las seis integraciones heredadas requieren CENTAURO_REAL_ATLAS=1 y una base dedicada: no se habilitaron contra los datos existentes ni se cuentan como aprobadas. La lectura real acotada tiene evidencia separada.

25 casos nuevos contando parametrizaciones: ID independiente, caso vacío, notas/archivo/reapertura, cuatro referencias/quinta rechazada, duplicados/orden, mismo ticker con identidad distinta, aislamiento de casos, validación backend de tipos/tamaño/texto, errores sin secretos, exportación estable, esquema futuro/incoherente, operación inválida sin crear archivo, conflictos entre sesiones y tras una lectura lenta. AppTest cubre vinculación, sesión nueva, apertura/falla, borrador conservado, asociación ausente sin borrado y retirada del snapshot antiguo.

### Migración

La fixture crea una base previa con annotations, nota/favorito y PRAGMA user_version=7. La migración preserva el documento exacto y ese valor, admite repetición y se reabre desde un proceso Python nuevo que comprueba ambos módulos. No se atribuye esta fixture al estado real: en este PC el archivo se inicializó al crear el caso de validación.

## Prueba real del producto

Caso creado desde la UI: `31c082ac1e2a44988593d943d1a7c1c3`, **CB-RP-001 · AAPL**. Se guardaron objetivo/nota, se vinculó desde Mis datos mediante lectura canónica nueva y se editó/guardó la nota. Estado activo, revisión 3, una referencia. El ejemplo permanece en el cuaderno.

Extracción real: `6c25cdb202ba654b747b0122034119355f064d04587e4482587f6e90b95a746c`, AAPL/2026-10-23, Massive, diario y ajustado. Snapshot vinculado: `df99248d00469e97deccf436a59a19fb699d56927236b7fc33a183e90477ee77`. El fingerprint consta en la exportación técnica; no es URI ni credencial.

Se detuvo únicamente el Streamlit del checkout, sin trabajos activos, y se ejecutó Iniciar-Centauro-Bridge.cmd desde Windows. Servidor Linux **PID 10371→10495**; lanzador Windows PID 25724. La secuencia queda en runtime-before-restart.json, stop.json, windows-launcher-restart.json y runtime-after-restart.json. No se reinstaló el entorno.

persistencia-before.json y persistencia-after.json comparan todos los campos del caso y sus referencias: **idénticos tras reiniciar**. Sólo incluyen el caso creado para esta validación. El helper normaliza tuplas a arrays JSON antes de comparar; su primera comparación sin normalizar dio un falso negativo, corregido sin cambiar la persistencia del producto.

En sesión nueva, la UI recuperó el expediente sin credenciales y mostró **No verificado: activa el perfil original**. Tras activar privadamente la configuración existente se pulsó Abrir y verificar datos: lectura confirmada a `2026-10-26T01:21:07.463234+00:00`, **1 barra, 1 página y 0 duplicados**, origen páginas canónicas de Atlas, integridad verificada. La referencia histórica nunca se presentó como certificación actual.

Jobs conservados sin cambios: `6f298da11f34448186de6f0861d326b2` y `70a359c121c14dd183585a553658c3d2`. No se creó una extracción, no se llamó a Massive ni se escribió en Atlas en esta entrega. La extracción nueva/reutilización del core pertenece a entregas anteriores; sus regresiones están incluidas en la suite actual.

## Revisión visual y accesibilidad

Capturas verificadas de ancho completo del viewport **1440×1000** y **390×844**, inventariadas con propósito y dimensiones reales. Son vistas desplazables de la app, no el escritorio Windows ni toda la página vertical. Se excluyeron tomas iniciales con composición incompleta de la barra lateral; las imágenes no se retocaron ni ampliaron.

Móvil: formulario, estados y acciones legibles, gráfico con precio, volumen y eje temporal UTC. Anchura de documento/main 390/390; documento escritorio 1440. Captions calculados: **opacity: 1**, color rgb(181, 194, 174), #B5C2AE. Sin cambio CSS necesario.

Teclado: Tab desde Guardar expediente enfoca Reabrir versión guardada; outline calculado rgb(121, 174, 96) solid 2px. Objetivo obligatorio presenta error junto al campo y conserva el borrador. Conflictos y ausencia de catálogo se verificaron con AppTest sin alterar el catálogo real.

**Zoom nativo 200 % pendiente**, no expuesto por la herramienta. prefers-reduced-motion observado false: activación no probada. Reflujo móvil o reglas CSS no sustituyen estas comprobaciones.

## Conservación y entrega

Auditoría contra la base inicial: 30 archivos protegidos intactos (core, ingesta, lector, Atlas, fuentes, perfiles y tema), jobs iguales y ningún archivo previo eliminado. Cambios limitados a ocho Python de Expedientes/integración/tests y documentación. Ediciones anteriores completas en docs/history/pre-cb-rp-001-*.

Sin acceso/cambios en Pegazu, dependencias, lanzador, seguridad, credenciales o permisos Atlas. ZIP con código/MD completos, patch frente al inicio de esta entrega, pruebas, capturas, ejemplo técnico y manifest SHA-256 verificado; excluye SQLite privados, .env, .git, .venv, cachés y backups privados. Se sanitizan las copias públicas de documentos históricos cuando corresponde; checkout y respaldo privados se conservan.

## Evidencia histórica separada

- **Biblioteca anterior:** WSL/CPython 3.11.16, 251 aprobadas y 6 omitidas, lectura/inspector reales. Documento completo: docs/history/pre-cb-rp-001-validation.md.
- **HBT-CEN-004:** 238 aprobadas y 6 omitidas, reutilización real y lanzador Windows/WSL. No son jobs de CB-RP-001.
- **Entrega UI anterior, evidencia externa:** Linux, CPython 3.11.17; pytest -q -ra: 194 aprobadas y 6 omitidas; ruff check . aprobado; arranque y revisión con datos de demostración. No corresponde a la ejecución actual.

Pendientes: aceptación de este módulo antes de CB-RP-002, zoom nativo 200 %, movimiento reducido activado, carga masiva, comparación real multiactivo y deuda global Ruff/formato. No hay Laboratorio, multiusuario, importación de expedientes ni trading.
