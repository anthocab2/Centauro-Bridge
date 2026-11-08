# CB-RESEARCH-ESE-001 — Prueba real de la instalación local

Fecha de corte: **8 de noviembre de 2026**, America/La_Paz. Resultado: recorrido local con datos reales de **ESCO Technologies (ESE)** completado y guardado. Esta prueba acredita funcionamiento y continuidad del recorrido descrito; la conclusión de inversión sigue siendo provisional.

Este informe documenta la instalación existente en el PC del propietario. La publicación incluye documentación y un resumen de evidencia, no una distribución completa de esa instalación. Hay desarrollo anterior pendiente de publicar en el checkout; el código del motor y de la interfaz no cambió durante esta prueba de ESE. La autorización posterior del propietario permite este commit/push y sustituye las restricciones de publicación de los encargos anteriores para estos archivos.

## Acceso, cuentas y almacenamiento

- Se creó la cuenta local de prueba solicitada mediante el servicio existente de cuentas, con respaldo privado previo y comprobación de integridad SQLite. El acceso se comprobó desde la interfaz real. El correo y la contraseña no se incluyen en este informe ni en la evidencia pública.
- La contraseña cumple la regla existente de 15–128 caracteres y se almacena mediante Argon2id. El correo identifica una cuenta de Centauro: no supone acceso a Gmail ni autenticación con Google.
- La instalación se abre con **Iniciar-Centauro-Beta.cmd**, o con su acceso directo al servidor, y usa **http://127.0.0.1:8530/**. El servidor local debe estar encendido. Esta dirección no publica la aplicación en Internet ni permite acceder desde otro teléfono escribiendo su propio `127.0.0.1`.
- Las cuentas, sesiones, expedientes, notas, referencias y análisis guardados permanecen en `%LOCALAPPDATA%/CentauroBridgeWebBeta/beta.sqlite3`. Las series de mercado de este recorrido están en MongoDB Atlas; la base local conserva sus vínculos y resultados guardados.
- **Mantener sesión** conserva una sesión durante hasta 30 días; no es acceso permanente. Cerrar sesión la revoca. La ventana instalada y el navegador integrado pueden tener sesiones diferentes aunque utilicen la misma cuenta y el mismo servidor.
- No se eliminaron las cuentas ni investigaciones anteriores. La cuenta adicional creada exclusivamente para probar aislamiento quedó deshabilitada al terminar, con sus sesiones revocadas.

El recorrido se operó en el navegador integrado conectado al backend local real. No se atribuye a esta prueba una validación visual completa de la ventana instalada de Windows ni de la demo pública.

## Conexiones y alcance autorizado

Se añadió una conexión privada limitada a la cuenta solicitada, al ticker ESE y al periodo 2025-01-02–2026-11-06. Conserva el destino Atlas, el directorio de trabajos y el bloqueo global del motor existente. Las conexiones anteriores permanecieron intactas. La configuración y su respaldo se guardaron fuera del repositorio.

El propietario confirmó **Stocks Starter activo hasta el 9 de noviembre de 2026**. Una petición diagnóstica acotada de barras diarias de ESE confirmó datos disponibles; no identifica automáticamente el plan exacto ni constituye una auditoría de facturación. El destino Atlas se comprobó en nivel **FREE** y la interfaz confirmó conectividad. Las extracciones posteriores, junto con su lectura canónica, acreditan almacenamiento y verificación más allá del ping.

Se registró un coste incremental esperado de cero para esta ejecución bajo los planes existentes, sin contratación ni cambio de nivel. Es una estimación de alcance, no una factura comprobada. La conservación y uso posterior de los datos quedan sujetos a los derechos vigentes de la cuenta y de las fuentes; no se afirma una licencia perpetua. La revisión de términos y precios corresponde a la fecha de corte y debe repetirse ante cambios de plan.

## Recorrido ejecutado en la aplicación

1. Entrar con la cuenta solicitada y comprobar el espacio privado.
2. Comprobar Atlas, revisar cada solicitud de extracción y confirmar su ejecución.
3. Esperar el estado **Verificado** y usar **Verificar e incorporar a Mis datos**.
4. Abrir los datos, consultar tabla, precio/volumen y procedencia, y vincularlos al expediente propio.
5. Guardar objetivo y notas; abrir Laboratorio, calcular y guardar seis análisis.
6. Solicitar de nuevo el intervalo de 2026 y elegir **Reutilizar referencia**: siguieron existiendo exactamente dos trabajos ejecutados, sin una nueva descarga.
7. Cerrar sesión, reiniciar el servidor local, entrar de nuevo y reabrir expediente y análisis guardados.

La amplitud solicitada excedía el límite existente de 366 días por solicitud, por lo que se ejecutaron dos trabajos desde la UI, sin modificar ese límite ni sustituir el motor por una descarga externa:

| Referencia | Intervalo solicitado | Observaciones diarias verificadas |
| --- | --- | ---: |
| ESE 2025 | 2025-01-02–2025-12-31 | 250 |
| ESE 2026 | 2026-01-01–2026-11-06 | 214 |
| Total de ambas referencias | Dos intervalos separados | **464** |

El primer dato observado de 2026 corresponde al 2 de enero. Las cantidades se comprobaron en las referencias reales y en el lector canónico. No se publica aquí OHLCV, gráficos de mercado, exportaciones ni valores de retorno, volatilidad o drawdown.

## Expediente e investigación

Título guardado: **ESCO Technologies (ESE) — Análisis integral — 2026-11-08**. El expediente quedó en revisión 4, con objetivo, notas y dos referencias vinculadas. La pregunta central examina crecimiento sostenible y valoración razonable; el texto distingue hechos públicos, previsiones e interpretación.

Las notas incorporan referencias documentales sobre el negocio y Megger, cinco hipótesis y las limitaciones del análisis. H1–H3 quedaron parcialmente respaldadas; H4 cuenta con observaciones descriptivas, con baja confianza causal; H5 permanece indeterminada por falta de una base financiera posterior a Megger y comparables de valoración suficientemente consistentes. No se emitió recomendación de compra o venta.

La aplicación rechazó URLs en las notas conforme a su validación existente. Se guardaron títulos, fechas e identificadores de documentos SEC en texto simple; no se cambió esa regla. Las notas completas y los resultados permanecen privados porque contienen datos y métricas derivados de la fuente de mercado.

| Análisis guardado | Intervalo | Cierres observados |
| --- | --- | ---: |
| Año 2025 | 2025-01-02–2025-12-31 | 250 |
| Año 2026 hasta el corte disponible | 2026-01-01–2026-11-06 | 214 |
| Ventana previa al anuncio | 2026-04-08–2026-04-14 | 5 |
| Ventana del anuncio, incluido cierre previo | 2026-04-14–2026-04-22 | 7 |
| Ventana previa al cierre de la operación | 2026-09-24–2026-09-30 | 5 |
| Ventana del cierre, incluido cierre previo | 2026-09-30–2026-10-08 | 7 |

Se utilizaron las métricas existentes: retorno acumulado de precios, volatilidad muestral anualizada con factor 252, caída máxima y curvas base 100. Las ventanas pequeñas tienen cuatro o seis retornos y longitudes distintas; no constituyen un estudio de retornos anormales. La coincidencia con anuncios no demuestra causalidad, y el anuncio de abril coincidió con información preliminar de resultados. Tampoco se calculó una métrica conjunta de 2025 y 2026: las referencias permanecen separadas.

## Comprobaciones y evidencia

El [resumen JSON publicable](../evidence/cb-research-ese-001/summary.json) deriva de los registros locales de esta ejecución. Excluye identificadores privados, correos, credenciales y valores de mercado. Es evidencia resumida de la instalación probada; por sí sola no permite reproducir los datos privados desde un clon público.

| Comprobación | Resultado y alcance |
| --- | --- |
| Acceso real | Cuenta creada; entrada, salida y nueva entrada observadas en la UI local. |
| Integridad | SQLite `quick_check` correcto; documentos guardados comprobados por SHA-256 y snapshots contrastados con la lectura canónica. |
| Aritmética independiente | **18 métricas y 488 puntos comprobados**, en seis análisis; dos lecturas Atlas, cero llamadas Massive y cero escrituras durante este verificador. |
| Aislamiento entre cuentas | **19 controles HTTP aprobados**: recursos de A no accesibles para B, listas propias vacías y acceso anónimo rechazado. |
| Persistencia | Expediente, objetivo, notas, revisión y seis análisis idénticos tras reiniciar el servidor; reapertura posterior desde la UI. |
| Reutilización | Referencia reutilizada y dos trabajos ejecutados conservados, sin tercer trabajo. |
| Configuración | Cambio español/inglés/español y movimiento sistema/reducido/sistema; preferencias originales restauradas y comprobación del servidor correcta. |
| Asistente | Panel y vista previa de contexto local comprobados; llamadas externas desactivadas, envío bloqueado por la política vigente de contexto sintético. |
| Suscripciones | Pantalla informativa **Próximamente**, sin cobros. |
| Código del producto | Comparación con la línea base de `src` y `frontend/src`: ningún cambio durante este recorrido ESE. |

La comprobación aritmética usó Decimal con precisión 40 y fórmulas separadas de las funciones de cálculo del producto: variación entre cierres, varianza muestral con divisor n−1, anualización y máximo acumulado para drawdown. Se exigió una diferencia absoluta de como máximo 1e−10. Se contrastaron fechas, base 100, retornos y drawdowns de cada punto. Los 488 puntos incluyen los intervalos pequeños ya presentes en las 464 observaciones; no son 488 barras únicas. Es independencia del cálculo, no una auditoría realizada por otra persona.

El aislamiento se comprobó contra el servidor HTTP real con login y CSRF normales de una cuenta B temporal. Los recursos ajenos devolvieron 404 y el acceso anónimo al expediente devolvió 401. Esta evidencia es de API, no una prueba visual con B. Al terminar se revocaron las sesiones de B y se deshabilitó únicamente esa cuenta de prueba.

No se volvieron a ejecutar las suites completas Python/frontend como parte de este cierre documental. Los totales de suites de entregas anteriores conservan su fecha y no se presentan como pruebas nuevas de ESE.

## Límites y continuación

- Se reinició el servidor de la aplicación; **no Windows**. Sigue pendiente comprobar continuidad después de apagar y encender el PC.
- La captura de pantalla falló. Se observó el estado de la UI mediante su árbol de accesibilidad, sin declarar capturas finales ni aceptación visual completa de escritorio/móvil.
- No se implementaron unión de series de años distintos, indicadores avanzados de volumen, estudio causal de eventos, valoración definitiva ni coordinación de agentes.
- No se activó IA externa, cobros ni despliegue público. La demo, la instalación local y una futura web pública son alcances distintos.
- El PDF para compartir y el ZIP del encargo inicial no se produjeron después de que el propietario redirigiera el trabajo a probar la aplicación local.
- Un clon del repositorio no restaura cuentas, investigaciones ni permisos privados. La recuperación requiere los respaldos locales y la configuración autorizada de Atlas/Massive; no deben sustituirse las bases activas por archivos de una demo.

## Fuentes públicas utilizadas en la investigación

Referencias de la revisión con corte al 8 de noviembre de 2026; no se incluyen documentos privados ni series licenciadas:

- [ESCO, Form 10-K del ejercicio 2025](https://www.sec.gov/Archives/edgar/data/866706/000110465925117276/ese-20250930x10k.htm).
- [ESCO, Form 10-Q a junio de 2026](https://www.sec.gov/Archives/edgar/data/866706/000110465926093266/ese-20260630x10q.htm).
- [Anuncio de Megger, exhibit del 15 de abril de 2026](https://www.sec.gov/Archives/edgar/data/866706/000110465926043869/tm2611891d1_ex99-1.htm).
- [Form 8-K sobre el cierre de Megger](https://www.sec.gov/Archives/edgar/data/866706/000110465926113300/tm2626186d1_8k.htm).
- [ESCO, resultados del ejercicio 2025](https://investor.escotechnologies.com/news-releases/news-release-details/esco-reports-fourth-quarter-and-fiscal-2025-results).
- [ESCO, anuncio de publicación de resultados del cuarto trimestre de 2026](https://investor.escotechnologies.com/news-releases/news-release-details/esco-technologies-announces-fourth-quarter-2026-earnings-release).
- [Massive, planes de acciones](https://massive.com/stocks), [términos de datos de mercado](https://massive.com/legal/market-data-terms-of-service) y [MongoDB Atlas, límites del nivel gratuito](https://www.mongodb.com/docs/atlas/reference/free-shared-limitations/).
