# Demo Day — Centauro Bridge

> **Historical local demonstration:** real-data steps depend on the owner's
> private installation and state. Earlier CB-RP-001 statements about a pending
> Laboratory precede the CB-RP-002 implementation recorded below; test totals
> belong to their original milestones. For a proposed safe public walkthrough,
> see the [demo review](portfolio-demo-proposal.md). No new recording is claimed.

## Qué resuelve

Centauro Bridge convierte un extractor de datos de mercado en una herramienta local que permite configurar origen y destino, ejecutar trabajos identificables, verificar lo almacenado, explorar sus barras y reutilizar una extracción existente. Su utilidad para investigación está en conservar la procedencia y hacer comprobable el recorrido de los datos.

La nueva biblioteca permite consultar registros y documentos canónicos sin entrar al portal Atlas, manteniendo una separación clara entre el dato, su extracción y los trabajos que lo obtuvieron o reutilizaron.

## Recorrido de cinco minutos

1. **Inicio:** mostrar un conjunto y dos trabajos. Explicar que la reutilización no duplica el conjunto.
2. **Mis datos:** abrir AAPL/23-10-2026 con el perfil real. Pulsar Verificar y abrir datos. Mostrar una barra, una página, cero duplicados y fecha de lectura.
3. **Gráfico:** precio y volumen comparten el eje UTC. Sólo hay una barra porque la prueba real fue pequeña; no se fabricó una serie larga.
4. **Registros exactos:** mostrar OHLCV completos y exportaciones. El volumen verificado es 39539690.012018, sin redondearlo para embellecerlo.
5. **Procedencia:** mostrar referencia, hashes y el documento canónico consultado desde la app. Los controles son de lectura; no existe un editor arbitrario de Atlas.
6. **Nueva extracción:** revisar la misma solicitud y mostrar el aviso de conjunto existente. La revisión no inicia un trabajo. Iniciar sólo si se quiere demostrar otra ejecución autorizada.
7. **Actividad:** enseñar el trabajo original y el reutilizado, ambos verificados. **Investigación:** explicar notas locales y comparación; la muestra real sólo tiene un conjunto, por lo que la comparación aún necesita otro.

## Qué está probado y qué no

El recorrido real original/reutilización pertenece a las entregas anteriores y se conserva. Esta entrega vuelve a leer los datos, verifica documentos dentro de la UI y comprueba que no cambian jobs, hashes ni ledger. Las pruebas automáticas incluyen revisión sin envío, doble envío, exactitud de exportaciones, notas, separación de destinos y comparación con fixtures.

La lógica de comparación está implementada, pero no se presenta como comparación real de dos activos ya ejecutada. No se midió rendimiento masivo. Tampoco hay trading, IA predictiva, planificador ni multiusuario. La demo sintética es un ejemplo separado y rotulado.

Si Atlas no responde durante la exposición, explique el error concreto o use el ejemplo DEMO indicando que no acredita conectividad. No cambie contraseñas, certificados, red o permisos por ensayo.


## Demostración de Expedientes — CB-RP-001

Abra Expedientes y seleccione CB-RP-001 · AAPL. Explique que el caso identifica una pregunta de investigación, mientras que destino + extracción identifican el dataset. Muestre objetivo, nota y referencia persistentes. La evidencia de esta entrega comprueba su reapertura tras parar y arrancar desde Windows. Active el perfil existente y pulse Abrir y verificar datos: una barra AAPL/2026-10-23, una página canónica y cero duplicados. No hace falta otra extracción para enseñar esta función.

La nota y referencia persisten; el estado Verificado sólo corresponde a la lectura mostrada y su hora. El módulo no formula estrategias ni hace trading. CB-RP-002, el Laboratorio reproducible, todavía no está implementado. Resultado actual: 276 pruebas aprobadas y 6 omitidas; los resultados anteriores del documento son históricos. Consulte validation.md para límites y evidencia actual.

## Laboratorio — CB-RP-002

El Laboratorio ya está implementado. Abra el expediente AAPL y consulte el análisis guardado; se marca histórico y puede abrirse sin conexión. Active el perfil original para Calcular y releer Atlas. AAPL tiene una barra: mostrar No calculable acredita el control de suficiencia, no un fallo de conexión.

Para explicar comparación y fórmulas, use **Ver demo de dos series sintéticas**, indicando expresamente que no son datos reales. Muestre base 100, N, retorno acumulado, volatilidad, drawdown, metodología y exportación. La demo no se guarda en expedientes reales. La comparación multiactivo real permanece pendiente. El resultado actual y las comprobaciones visuales pendientes están en [validación](validation.md).
