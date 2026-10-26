# Laboratorio de Investigación Financiera — CB-RP-002

Implementación descriptiva del 26/10/2026. Usa Expedientes y el lector canónico, sin conectar Pegazu, modificar el motor, ejecutar trading ni crear extracciones automáticamente. Se aplicó MTE v2.0: gate de entrega anterior, respaldo de cambios/estado, módulos pequeños, pruebas dirigidas, suite completa y evidencia con límites explícitos.

## Flujo y contratos

`DatasetInputRef` fija destino, extracción, snapshot, proveedor, ticker, ajuste, intervalo y rango original. `AnalysisSpec` fija case_id/revisión, una a cuatro referencias ordenadas, fechas, versión `descriptive-v1`, intersección y 252 sesiones/año. Su fingerprint SHA-256 usa JSON canónico y excluye horas e identidad de ejecución. Cambiar referencia, rango o parámetros cambia la especificación; calcular de nuevo la misma especificación conserva fingerprint pero recibe otro `analysis_run_id`.

`compute(spec, inputs)` es puro: no accede a red, UI, disco ni reloj. `LaboratoryService.calculate` comprueba caso activo, revisión y membresía; llama a `CaseService.open` para cada referencia. Deben coincidir solicitud, proveedor, destino, extracción y snapshot, incluido el hash de las capturas. Una referencia inaccesible o cambiada aborta el análisis completo; no se descarta una serie silenciosamente. Se comprueba otra vez la revisión al terminar. No se usa una previsualización antigua como lectura nueva.

`AnalysisDraft` contiene resultado y horas de lectura/cálculo. `AnalysisStore.save` valida y guarda bajo BEGIN IMMEDIATE, comprueba revisión/asociaciones otra vez y conserva un documento inmutable con checksum. Guardar dos veces el mismo run_id no crea duplicados. Recalcular genera otra ejecución y permite conservar ambas. `history(case_id)` lee disco sin consultar Atlas, sin migrar por una lectura y sin certificar integridad actual.

## Metodología visible

Sólo precios de cierre finitos y positivos, timestamps con zona horaria y orden estricto. Se rechazan booleanos, cadenas, NaN/Inf, cierres no positivos, desorden, timestamps ingenuos y más de una observación por fecha de sesión. BSON Int64 se acepta; Decimal128 no se convierte implícitamente. El lector canónico mantiene sus reglas originales; la capa analítica no lo modifica.

La fecha de sesión se deriva del timestamp en `America/New_York`, incluyendo DST. No se implementa un calendario bursátil ni detección de festivos. El proveedor describe sus agregados de acciones en ET y el ajuste de splits: [Massive Custom Bars](https://massive.com/docs/rest/stocks/aggregates/custom-bars). El ajuste no demuestra inclusión de dividendos. Los huecos se muestran como cierres observados sucesivos y no se rellenan.

Sólo se comparan series del mismo destino, proveedor, ajuste e intervalo diario. Después del filtro temporal, todas usan la intersección de fechas. Se muestran N disponible, N en rango, N alineado y cobertura respecto al rango de cada serie. Sin intersección se conserva un resultado vacío con explicación. El inicio de base 100 es el primer cierre común, no necesariamente el inicio de la extracción original.

| Resultado | Fórmula | Mínimo |
| --- | --- | --- |
| Retorno observado | close[t]/close[t-1] − 1 | 2 cierres |
| Retorno acumulado | último/primero − 1 | 2 cierres |
| Base 100 | 100 × cierre/primer cierre común | 1 cierre |
| Volatilidad anualizada | stdev muestral de retornos, ddof=1, × √252 | 3 cierres / 2 retornos |
| Drawdown máximo | mínimo de base100/máximo acumulado − 1 | 2 cierres |

Drawdown usa signo no positivo. Las métricas insuficientes guardan null y `insufficient_observations`, junto con N; la UI presenta **No calculable**. Un punto base 100 no acredita un retorno. La anualización es una convención descriptiva; no demuestra riesgo futuro ni retorno total.

## Persistencia y compatibilidad

`research.sqlite3` comparte annotations y Expedientes. La migración v1→v2 añade `analysis_runs` e índice por caso/fecha y actualiza sólo `research_schema`. Conserva exactamente annotations, research_cases, research_case_datasets y PRAGMA user_version. No modifica jobs.sqlite3 ni Atlas. La versión de exportación de ResearchCase sigue siendo 1, independiente de la versión SQLite.

Las lecturas de historial en v1 no migran; el primer guardado válido lo hace transaccionalmente. Esquemas futuros/incoherentes se rechazan. No se hace downgrade. Si se necesita volver a una versión de aplicación anterior, conserve el estado v2 y restaure una copia privada separada sólo con una decisión explícita: no sobrescriba el cuaderno con el ZIP.

Límites: 1–4 series, 10 000 observaciones por serie, 2 MB por resultado y 100 ejecuciones por expediente. Alcanzar un límite da un error y conserva todo el historial; no hay borrado automático, importación, multiusuario ni procesamiento masivo acreditado.

## UI y exportación

Abrir Laboratorio desde Expedientes conserva la selección. Calcular y Guardar son acciones separadas. Cambiar caso, rango, referencias o perfil invalida el borrador calculado. No se calcula en cada rerun. Se bloquea el cálculo sin perfil, con expediente archivado/vacío o trabajo activo.

Tarjetas, tabla derivada y gráfico normalizado proceden del mismo `AnalysisResult`. Metodología y referencias son visibles. JSON incluye especificación, identidad, resultados, horas y estado guardado/no guardado; CSV de métricas y CSV de curvas incluyen identidades. Se omiten título/objetivo/notas libres, configuración, credenciales y barras OHLCV originales. La exportación no importa análisis al cuaderno.

El historial dice **Último análisis guardado / Histórico, requiere revalidar**. Se puede consultar sin perfil. Una revisión posterior del expediente no borra ejecuciones previas ni las presenta como nuevas. Para revalidar, active el perfil original y pulse Calcular; si cambió el snapshot, revise y vuelva a vincular explícitamente desde Expedientes.

## Datos reales y demostración

El caso real CB-RP-001 · AAPL contiene una barra del 23/10/2026. En esta entrega hubo lectura autenticada, cálculo, guardado y reapertura por el servicio del producto; no acredita comparación real multiactivo ni métricas temporales con N suficiente.

La demo usa DEMO-A = 100,110,99 y DEMO-B = 100,100,100, del 6 al 8/1/2025. A: retorno acumulado −1 %, drawdown −10 %, volatilidad anualizada 224.499443… %. B: 0 %. Son fixtures sintéticas explícitas, no cotizaciones de Atlas; no se guardan en expedientes canónicos. Las pruebas comprueban estos valores y alineación parcial de hasta cuatro series.

## Evidencia y pendientes

Suite 319/6; ver [validación](validation.md) para logs, prueba real, reinicio y deuda global. AppTest cubre controles, demo, guardado e historial sin red, pero no sustituye capturas ni revisión de layout en un navegador. Pendientes: capturas finales de escritorio/móvil, navegación con teclado del nuevo módulo, zoom nativo 200 %, movimiento reducido activo y comparación real con varias observaciones/activos.
