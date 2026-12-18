# Registro de desarrollo

## CB-RESEARCH-ESE-001 — 8 de noviembre de 2026 (Bolivia)

Probada la instalación local con la cuenta solicitada y ESE: dos extracciones reales mediante la UI, 464 observaciones, expediente en revisión 4 y seis análisis guardados. Reutilización sin tercer trabajo; salida, reinicio del servidor y nueva entrada con expediente, notas y análisis conservados. Comprobación independiente de 18 métricas y 488 puntos; 19 controles HTTP de aislamiento A/B aprobados, con B deshabilitada al terminar. Configuración de idioma/movimiento restaurada; IA externa desactivada y Suscripciones Próximamente.

Sin cambios en el código del producto durante ESE. Plan Massive confirmado por el propietario, no por una API de facturación; datos en Atlas y cuentas/expedientes/resultados en SQLite local. No se reinició Windows ni se obtuvieron capturas finales. El [informe](cb-research-ese-001.md) y el [resumen de evidencia](../evidence/cb-research-ese-001/summary.json) delimitan los resultados. La autorización posterior permite publicar esta documentación; credenciales, datos de mercado y cambios anteriores ajenos a este commit permanecen fuera. Las suites completas históricas no se presentan como nuevas ejecuciones.

## CB-RP-001 — 25 de octubre de 2026 (Bolivia)

Gate comprobado: checkout aprobado, main/HEAD a409fa09bd30a7572801532f25f3eeabe73c67fa, cambios locales extensos conservados. Se guardaron 169 archivos previos y una copia privada de jobs antes de editar. El cuaderno real todavía no existía; Notebook/annotations era la única persistencia de investigación. Se verificó el manifiesto 6/6 del encargo.

MTE v2.0: lectura acotada de contratos y puntos de extensión; diseño de ResearchCase/CaseDatasetRef; migración aditiva y control de revisión; implementación en research/ y dashboard/cases.py; integración mínima en app.py. Ningún cambio en motor, lector, core, perfiles, dependencias ni lanzador. No se abrió ni modificó Pegazu. No se implementó CB-RP-002.

25 pruebas nuevas (contando parametrizaciones), dirigidas y después suite completa: 276 aprobadas, 6 omitidas. Se corrigió durante la revisión que una referencia desaparecida ocultara también la previsualización ya abierta. Ruff/formato de los ocho Python tocados y git diff --check pasan. Persisten tres avisos globales y 31 archivos con formato heredado; se reportan sin atribuir limpieza global.

Prueba real: crear CB-RP-001 · AAPL con objetivo/nota desde UI; vincular tras lectura canónica; editar nota y guardar revisión 3; parar el servidor sin jobs activos y arrancar mediante Iniciar-Centauro-Bridge.cmd desde Windows. PIDs Streamlit 10371→10495. Un proceso independiente comprobó igualdad exacta del expediente antes/después. La UI reabrió sin perfil mostrando No verificado y después permitió una lectura autenticada nueva. Una barra, una página y cero duplicados; los dos jobs anteriores no cambiaron. No se ejecutó extracción ni petición Massive.

La comparación del helper de evidencia se ajustó para normalizar tuplas a arrays JSON antes de comparar; no fue un fallo de persistencia del producto. La automatización usó el texto visible del desplegable porque su rol DOM no coincide con el rol publicado por accesibilidad; la vinculación funcionó sin modificar código.

Se conservaron documentos anteriores completos en docs/history/pre-cb-rp-001-*. La entrega incorpora guía/API/migración, validación actual separada de antecedentes, inventarios de capturas y manifest SHA-256. Sin credenciales/SQLite privados en ZIP; sin commit ni push.

## HBT-CEN-003B — diagnóstico y arranque del prototipo, 24 de octubre de 2026

- Se revisó el último resultado real: perfil activo, ping inicial correcto, dos fallos en preparación y sondeo Massive confirmado. Se conservó el informe real sin convertir ese resultado en integración validada.
- El adaptador ahora marca la operación que falla; el diagnóstico añade clase, timeout y señales acotadas sin publicar excepciones privadas. Se mantienen códigos, estados y contrato `bar_count=null`.
- Se añadió **Usar perfil local** mediante el resolvedor existente, un perfil público que conserva el alias actual y un lanzador de primer plano con puerto 8504, estado estable y entrada privada opcional. No se rellenan campos secretos ni se inicia una extracción al cargar un perfil.
- La revisión detectó que una entrada privada podía ignorarse si el TOML apuntaba a otras variables. El modo privado ahora rechaza esos enlaces antes de pedir claves; se cubrió con dos regresiones, con y sin variables alternativas existentes.
- README y guía completa usan el mismo arranque; se añadieron inicio paso a paso, diagnóstico y guion para Demo Day. La recuperación/reanudación se distingue expresamente de una extracción `new` y de `reused`.
- Pruebas dirigidas finales: 131 aprobadas en Linux/CPython 3.11.17; Ruff aprobado; salud HTTP local 200. Se documentaron los fallos previos por visibilidad de procesos del entorno restringido y se verificó fuera de esa restricción sin relajar la identidad de trabajadores.
- No se accedió a Massive/Atlas ni al equipo Windows desde esta copia. Corrección preparada para aplicar conservando el checkout local; la validación real sigue pendiente. Motor, persistencia, dependencias, cambios locales originales y estado real sin modificaciones. Sin commit ni push.

## HBT-CEN-003A — verificación real, 24 de octubre de 2026

- Perfil activo observado en la misma pestaña 19/8504. Ping inicial correcto a las 04:01:28 UTC; huella pública del destino contrastada con la plantilla SRV oficial previa. Sin leer secretos ni recargar/reiniciar.
- Solicitud real AAPL/2026-10-22, ajustada, y una reanudación. Ambos trabajos conservados con la misma extracción, perfil, destino y solicitud; fallaron en preparing con connection antes de la llamada al extractor Massive. Resultado null y almacenamiento partial_or_unknown, tal como informa el core.
- Segundo ping fallido; sondeo Massive independiente confirmado a las 04:05:17 UTC. La causa exacta del transporte Atlas no está demostrada. Sin cambios de accesos, TLS, recursos ni diagnóstico global repetido.
- Bloqueo por entrada privada superado. Apertura, extracción new verificada y reused siguen pendientes. Informe anterior archivado íntegro, documentos completos y tres capturas actuales incorporados al ZIP. Sin cambios funcionales, suite repetida, commit ni push.


## HBT-CEN-003A — continuación en 8504, 23 de octubre de 2026

- Verificados los tres hashes del paquete de continuación. Sin repetir auditoría completa ni diagnóstico de red.
- Pestaña anterior ausente, selección 18 fallida; ningún proceso Streamlit ni listener en 8501/8504. Estado leído sin escritura, jobs=[], bloqueo libre y hashes conservados. No se infiere quién cerró la sesión.
- Recuperado el servidor ausente en loopback:8504, mismo checkout/estado; proceso 4632 y salud HTTP 200. Nueva pestaña 19 preparada con alias y Massive. Sólo falta URI privada y activación con la contraseña existente; no se pidió cambiarla.
- Corregida la separación histórica/actual de lista de acceso y disponibilidad de pestañas; necesidad de modificar la /32 desconocida, sin cambios en Atlas. Añadidos registro de recuperación y captura de 319 × 572.
- Ping, extracción, lector y reutilización no ejecutados mientras falte activación. Documentos completos actualizados, sin cambios funcionales, suite repetida, commit ni push.

## HBT-CEN-003A — credencial y conectividad, 23 de octubre de 2026

- Cinco hashes del paquete verificados. Runtime, proceso, estado, main/HEAD y jobs=[] contrastados. Se reutilizaron proyecto, clúster FREE y usuario; ninguna creación ni modificación de red.
- Paso privado confirmado por el usuario: contraseña guardada y perfil activado. No se recibió el secreto ni se cambió la contraseña desde el agente. Las pestañas dejaron de estar disponibles; se solicitó sólo localizar la sesión activada, sin reiniciar el servidor.
- Plantilla actual obtenida en Connect, con TLS, authSource y replicaSet. SRV UDP resolvió; TCP de DNS agotó espera. Tres nodos con DNS/TCP alcanzables, TLSV1_ALERT_INTERNAL_ERROR con SNI correcto y verificación completa. PyMongo hello sin credenciales reproduce la alerta. Registro nuevo por nodo; no se usan los éxitos TLS históricos no registrados para cerrar criterios.
- Lecturas de rutas y proxy/VPN acotadas; sin cambios globales. Reflexión HTTP y HTTPS con IPs distintas; egreso Atlas desconocido, sin nuevas /32 especulativas ni rangos amplios.
- El usuario identificó 8501; se comprobó que usa el estado UI. Se preparó 8504 con el estado acordado y se pidió reutilizar privadamente la URI allí, sin cambiar otra vez la contraseña. Un contraste acotado registró TLS 1.2 y 1.3 correctos además de una alerta; no se fijó versión TLS ni se afirmó causa raíz.
- Se corrigieron fecha general y alcance de «creación del usuario DB y de la entrada /32 completada». Documentos y evidencia actualizados; pruebas funcionales no ejecutadas. Sin suite repetida, código funcional, commit ni push.

## HBT-CEN-003A — reanudación desde formularios, 23 de octubre de 2026

- Paquete de revisión: cuatro hashes verificados. Se reutilizaron el proyecto y clúster FREE existentes. Usuarios y lista IP vacíos comprobados antes de enviar, sin duplicar recursos.
- Se creó el usuario DB con readWrite sólo sobre centauro_bridge_mvp y acceso al único clúster; se creó una entrada /32 y se observó Active. Sin permisos globales, servicios de pago ni modificaciones en otros proyectos.
- Error del agente: un marcador de ocultación leído de un campo protegido se interpretó como contraseña real. No hay autenticación acreditada. Se abrió Edit User, sin cambiar la contraseña; se solicitó la intervención humana exigida por la política explícita de mcp__cua_repl para cambios de credenciales. Sin rechazo automático ni nueva petición de autorización general.
- SRV agotó el tiempo de espera. URI estándar oficial con TLS: tres nombres resueltos, TCP alcanzable, TLS inestable. Muestras HTTPS de egreso variables, también sin caché; no se añadieron rangos ni nuevas IPs especulativas. Ping sin confirmar.
- Massive confirmó la prueba limitada de AAPL/2026-10-22 a las 21:03:35.604441 UTC, sin guardar datos. jobs=[]. Extracción, lector y reutilización siguen no ejecutados; no se declara VALIDADO.
- Documentos completos y dos capturas actuales añadidos. Sin cambios funcionales, CSS, dependencias, tests, .env original, commit ni push. La suite 194/6 y Ruff siguen como antecedentes UI; las comprobaciones independientes pendientes se conservan.

## HBT-CEN-003A — preparación del destino propio Free, 23 de octubre de 2026

- Se verificaron siete archivos del encargo, entorno Windows/Python 3.11.15, main/HEAD histórico, 119 hashes iniciales y jobs=[]. Se conservaron código y cambios previos.
- En la organización propia, con Organization Owner, no existía CentauroBridge. Se creó el proyecto y centauro-bridge-mvp, seleccionando Free, $0/hour, AWS us-east-1; el portal mostró FREE, ACTIVE y ready to use. Sin backups, autoscaling, muestras ni servicios de pago.
- Se prepararon, sin enviar, un usuario dedicado readWrite sólo sobre centauro_bridge_mvp y restringido al clúster, y la IPv4 /32 del runtime Windows. Lista IP y usuarios previamente vacíos. Contraseña generada en privado dentro del formulario, sin persistencia declarada.
- El agente formuló una petición conversacional al aplicar la política de confirmación del navegador; no hubo rechazo automático de herramienta. Esa petición quedó resuelta en la reanudación siguiente. Pendientes su envío, conexión nueva, extracción, lector y reutilización. Los documentos y captura identifican el estado parcial; no se atribuye éxito funcional al aprovisionamiento.
- Sin modificar otros proyectos, permisos existentes, configuración WSL, código, pruebas, commit ni push. Las entradas siguientes conservan la historia del destino anterior y no son requisitos del destino propio.

## HBT-CEN-003 — acceso Google y verificación de Atlas, 23 de octubre de 2026

- Se completó el acceso al portal con la sesión Google de la cuenta indicada. Se supera el bloqueo anterior de inicio de sesión; el conector MCP no se volvió a probar.
- Se localizó Centauro en la organización de Javier. La cuenta tiene `Project Data Access Read Only`; los controles de edición de IP y usuarios están deshabilitados. Centauro tiene dos entradas `/32` activas y no `0.0.0.0/0`. Pegazu sí tiene `0.0.0.0/0` activa; se distinguieron ambos proyectos.
- La plantilla de conexión de centauro-cluster y su usuario visible no coinciden con la URI y el usuario locales. La copia `.env~` contiene la misma URI local. Sin reemplazar destinos ni modificar credenciales o controles de acceso.
- Se registró la intervención concreta de un propietario: habilitar la IP necesaria y proporcionar una conexión válida para el MVP de forma privada. No se contactó a terceros. Se guardaron tres capturas administrativas; se actualizaron los documentos completos y el ZIP.
- Se confirmó `jobs=[]`. Continúan pendientes extracción, lector y reutilización. Massive conserva su comprobación real previa. Sin cambios de código, pruebas nuevas, commit ni push.

## HBT-CEN-003 — comprobación ampliada en el PC, 23 de octubre de 2026

- Se aplicó el contexto con autorización explícita de PC, conservando el checkout Windows aprobado y sus cambios. Se comprobó Windows/Python 3.11.15 y la configuración pertinente en WSL. El repositorio original `centauro-atlas-bridge` contiene ambas credenciales; se usaron sin revelar valores ni modificar su `.env`. La conclusión previa de falta de credenciales queda superada.
- Perfil MVP activado en el dashboard del puerto 8504, con el mismo estado estable. La operación Massive AAPL/2026-10-22, ajuste activado, un día/límite 1, quedó confirmada a las 15:03:22.398393 UTC. Es una operación de conexión, no una extracción `new`.
- Atlas bloqueado antes de autenticación de base de datos: resolución SRV inexistente (`NXDOMAIN` en WSL, `ConfigurationError/dns_name_not_found` en Windows). El conector Atlas solicita reautenticación; el portal disponible muestra inicio de sesión. Se solicitó sólo esa intervención o una URI vigente en el campo protegido. Sin cambios de listas IP, usuarios, TLS ni planes.
- No se crearon trabajos ni hubo lectura canónica o reutilización. Se actualizan informe, evidencia, README y validación, con dos capturas reales de conexión sin secretos. No se modifica código ni se repite la suite; sin commit ni push.

## HBT-CEN-003 — 23 de octubre de 2026

- Encargo verificado: 9 hashes y 10 archivos; lectura dirigida del procedimiento real. Checkout `main`, HEAD `a409fa09bd30a7572801532f25f3eeabe73c67fa`, cierre UI local conservado. Los cinco archivos fuente consultados coinciden con el paquete de cierre aprobado.
- Preparación en Windows / CPython 3.11.15 con el entorno existente. Estado estable predeterminado y vacío; servidor local en 8504; sin trabajador activo. Se conservaron los servidores y estados aislados de validación anteriores.
- `MASSIVE_API_KEY` y `MONGODB_URI` ausentes en proceso, usuario y máquina; dashboard sin perfil activado. Resultado **BLOQUEADO por configuración**. Se indicó introducir ambas credenciales en campos protegidos, nunca por chat. No hubo consultas Massive, operaciones Atlas, extracción, lectura real ni reutilización.
- Se incorporan informe y evidencia JSON, y se actualizan README y validación. Sin cambios de código, pruebas o dependencias; sin repetir la suite histórica, sin commit ni push. Integración real, seis pruebas Atlas heredadas, zoom nativo al 200 % y pruebas de volumen siguen pendientes.

## Cierre puntual de HBT-CEN-002-UI

- Se midió en Streamlit real la opacidad 0.6 de los captions y se corrigió con `.stApp [data-testid="stCaptionContainer"] { opacity: 1; }`. Tras el cambio, las tres vistas de escritorio y Datos móvil devuelven opacidad 1 y color `rgb(168, 181, 164)`, sin atenuación en los antecesores.
- Se sustituyeron tres recortes de 948 × 1000 por capturas completas de 1440 × 1000. El de Extracciones se conserva de la entrega anterior y se renombra como `extracciones-recorte-948x1000.jpg`: se identifica explícitamente como recorte, tras fallar la captura completa de esa vista. El gráfico móvil renovado de 390 × 844 muestra precio, volumen y eje temporal. Se guardan estilos calculados e inventario de imágenes con hashes.
- Se registra como evidencia externa aportada por el usuario la revisión de la entrega UI anterior en Linux / CPython 3.11.17: `pytest -q -ra`, 194 aprobadas y 6 omitidas; Ruff aprobado; arranque y revisión con demo. El cierre actual sólo modifica CSS, documentación y capturas; no repite la suite completa anterior. Integración real Massive + Atlas y zoom nativo al 200 % siguen pendientes.

## HBT-CEN-002-UI — identidad Bosque

- Encargo confirmado por el usuario después de revisar el paquete de identidad y su HTML. Base local limpia y referencia remota `main` comprobadas en `a409fa09bd30a7572801532f25f3eeabe73c67fa`. No había cambios posteriores que reconciliar. El HTML separado coincide byte a byte con el del ZIP; sus instrucciones se aplican dentro del alcance visual autorizado.
- Tema oscuro con acento `#79AE60`, símbolo original como recurso del paquete y máscara CSS; se conservaron servidor local, CORS, XSRF y telemetría. El PNG no se modifica ni se presenta como vector. Inclusión en wheel y acceso desde otro directorio comprobados.
- Nuevas cabeceras y ayuda nativa, tarjetas de credenciales, métricas de selección y total leído, procedencia técnica en desplegable, línea de cierres opcional y Plotly con paleta oscura. Se mantiene la demo de diez barras del repositorio; las 22 filas ficticias de la maqueta no se importan.
- `DashboardSession`, Application Core, lector y motor conservados. Sin dependencias nuevas. Las pruebas de navegación ahora identifican el control por su clave estable, porque existe también un selector de tipo de gráfico. Se añadieron cuatro casos para línea/volumen con selección vacía o con datos, estados vacíos en UI y resolución del logo fuera del directorio del proyecto. La prueba de recorrido existente también comprueba que alternar el gráfico conserva tabla y conteos.
- Suite completa propia de Codex en Windows / Python 3.11.15: 194 aprobadas y seis integraciones Atlas omitidas; Ruff aprobado. La revisión visual detectó que Streamlit distingue botones `primary` y `primaryFormSubmit`: se amplió el estilo de texto oscuro para cubrir ambos. Se ajustó el margen superior para que la cabecera no quedara bajo los controles del servidor.
- Se documentan por separado validación del dashboard, propuesta HTML aportada y servicios reales. Massive + Atlas continúan pendientes por falta de credenciales; no se confunden datos sintéticos con cotizaciones o verificación remota.

## HBT-CEN-002 — 22 de octubre de 2026

- Base comprobada: `c046f7bfd8fbf25170d3d49705375684b86ba4ee`, sin avances en `main` al iniciar. Lectura dirigida de modelos, coordinador, estado, adaptador, ledger, raw, verificación y pruebas relacionadas. MTE v2 aplicado mediante revisión acotada y validación incremental. No se encontraron instrucciones `AGENTS.md` aplicables.
- Se conserva el Application Core y su protocolo. El dashboard Streamlit usa una fachada de sesión que delega inicio/reanudación/consulta al core existente, mantiene el directorio estable y consume cada envío explícito una sola vez. Los perfiles congelados y credenciales están en sesión, sin cambiar el entorno ni usar cachés compartidas.
- Conexiones explícitas con pruebas separadas de formato, ping Atlas y una operación Massive acotada. Ping no equivale a escritura; plan declarado no equivale a capacidad observada. Errores publicados mediante códigos y mensajes locales seguros.
- Separación mínima de identidad/hash y verificación pura en `ingestion/identity.py` e `ingestion/integrity.py`. Las rutas importables anteriores se conservan; el verificador legado sigue guardando su resultado. El lector reutiliza la misma verificación sin escrituras. Las 94 regresiones originales y las del core pasan.
- Lector canónico con comprobación previa del perfil/destino/solicitud/identidad, selección por ledger, reconstrucción de chunks, hashes y procedencia, comprobación del estado actual de Atlas y detección de cambios durante lectura. Valida OHLCV, ordena UTC, consolida duplicados exactos y rechaza valores incompatibles. El conteo pertenece al lector y no reescribe el histórico.
- Vista de datos con una única tabla filtrada compartida por el gráfico Plotly de velas y volumen. Serie DEMO sintética, claramente identificada, sin conexiones ni trabajos. Pruebas AppTest cubren perfil protegido, reruns, envíos repetidos, renovación de sesión, bloqueo de perfil, inicio incierto, reanudación y lectura fallida que retira el snapshot anterior.
- Dependencias de Streamlit, Plotly y pandas añadidas y fijadas en `uv.lock` para Python 3.11. Arranque real del servidor local y recorrido visual del ejemplo: diez barras, filtro desde el 5 de octubre con ocho barras. Capturas del panel guardadas en `docs/images`; no contienen credenciales. El recorrido visual es sintético y no acredita servicios reales.
- Evidencia externa aportada por el usuario: ChatGPT revisó una copia exacta de `c046f7b` en Linux, CPython 3.11.17 y su `uv.lock`: 140 aprobadas, seis integraciones Atlas omitidas y Ruff aprobado. La suite pasó fuera de restricciones de procesos del sandbox y sin cambios de código. Esta evidencia corresponde a HBT-CEN-001 y no es una ejecución propia de Codex ni una validación Linux de HBT-CEN-002.
- Codex ejecutó HBT-CEN-002 en Windows / CPython 3.11.15. Resultados detallados en `validation.md` y `validation-results.txt`. No había credenciales Massive/Atlas; integración real pendiente. IA, brokers, multiusuario, análisis avanzados, cancelación y colas excluidos.

## HBT-CEN-001 — 22 de octubre de 2026

- Lectura dirigida de configuración, Massive, Atlas/ingestion y sus pruebas. No se encontraron `AGENTS.md` aplicables en los ancestros del workspace ni en el árbol de origen. Se aplicó MTE v2 según el encargo: lectura acotada, modificaciones localizadas y evidencia de validación.
- Origen comprobado en `ca9e9270d4553ebaea80096e019974eae697fe3e`; destino inicialmente vacío. Se importaron únicamente los archivos consignados en `engine-provenance.json`, con historia nueva y sin documentación/investigación privada.
- Las 94 regresiones unitarias incorporadas pasaron antes de añadir el core. No se borraron ni modificaron para resolver fallos. Las seis pruebas Atlas originales se conservaron con una condición explícita de ejecución externa añadida en `conftest.py`.
- Nueva configuración congelada con referencias públicas y credenciales resueltas antes de crear el proceso. Única adaptación funcional en el motor: evitar dotenv cuando un trabajador recibe configuración explícita.
- Nuevos módulos de aplicación para CLI, validación, diagnósticos, adaptador, coordinación, trabajador y estado SQLite versionado. `portalocker` mantiene exclusión real; `psutil` verifica identidad de proceso más allá del PID.
- Conservación de los algoritmos originales de identidad/hash y persistencia única. Verificación independiente del éxito del transporte. Retorno vacío del extractor aceptado para reutilización/recuperación; ningún conteo de barras a partir de IDs raw.
- Pruebas nuevas de concurrencia entre procesos, supervivencia al cierre del coordinador, interrupción, reanudación, perfil fijo, destino distinto, secretos, 401/403/429, respuestas vacías y corrupción de evidencia.
- La integración sin red ejecuta el extractor y verificador reales con HTTP controlado y MongoDB simulado. `mongomock` 4.3 no acepta el argumento opcional `sort=None` de PyMongo 4.17 en bulk update; la prueba adapta únicamente ese argumento, exige que sea `None` y conserva el resto de la operación. No se modificó el motor por esta limitación del simulador.
- La CLI anterior no se instala como comando público: el punto de entrada del producto es `centauro-bridge`. Las utilidades internas anteriores siguen disponibles para regresión y no son la API de coordinación.
- Credenciales Massive/Atlas no disponibles en el entorno de esta entrega. No se conectó a servicios reales ni se escribió en una base remota. Ver procedimiento pendiente en `validation.md`.

## HBT-CEN-003B — comprobación Windows del 24 de octubre de 2026

**Corrección aplicada y pruebas locales aprobadas; integración real BLOQUEADA por TLS Atlas.** Se preservaron la sesión 19/8504, el perfil privado, el estado y los cambios locales. Las 27 bases y resultados del parche coincidieron. Único ajuste funcional de tests: comparar rutas con `Path` para Windows.

Primera ejecución dirigida: 130 aprobadas y una comparación de ruta Linux fallida. Después: seis tests del lanzador aprobados y **131 pruebas dirigidas aprobadas en 36.59 s**, `ruff check .` aprobado. Lanzador: rechazo del 8504 ocupado y HTTP 200 en prueba aislada sin credenciales; procesos de esa prueba cerrados. No se reinició el servidor real ni se ejecutó la suite completa por rutina.

Ping Atlas confirmado a las 16:57:15 UTC. Reanudación `d2cd2045a7334db88c5d32b65f634367`: `atlas_checkpoint_read`. Tras cambiar de red, reanudación `a0abff5b2a1940e995cb5fb9bb4a0bc1`: `atlas_run_read`. Ambas fallaron con AutoReconnect/SSLError, timeout=false y alerta TLS interna. El segundo trabajo terminó la lectura previa del checkpoint. Pruebas independientes sin credenciales, también con TLS nativo Windows, mostraron intermitencia. Dos direcciones observadas por MongoDB en conexiones exitosas coinciden con las /32 existentes; no se conoce el egreso de las fallidas. No se cambiaron credenciales, TLS, permisos, ACL, motor o dependencias.

Massive volvió a confirmar AAPL/2026-10-22 a las 17:05:10 UTC, límite 1 y sin almacenamiento. La vista Datos permitió intentar abrir el trabajo fallido; el lector devolvió read_failed y no abrió un dataset. No existe una extracción verificada. `new`, lector, gráfico real y `reused` siguen pendientes. No se inventaron conteos, IDs ni hashes canónicos.

Comprobación visual: nuevos detalles y ayuda visibles; 20 captions con opacidad calculada **1** y color `rgb(168, 181, 164)`. Capturas de sección completas en ancho de viewport **319 × 572**, sin etiquetarlas como escritorio 1440 ni página completa.

Se conserva como **evidencia externa de la entrega UI anterior**: Linux, CPython 3.11.17, `pytest -q -ra` con **194 aprobadas y 6 omitidas**, `ruff check .` aprobado y arranque/revisión con datos de demostración. Los 131 tests Linux de la corrección son otro antecedente separado. Las seis integraciones heredadas, zoom nativo 200 % y volumen/carga permanecen pendientes.

Documentos de aquella entrega: `real-integration-validation.md` y `real-integration-evidence.json` (no presentes en esta copia pública); [revisión de conexión pendiente](connection-support.md), [inicio](quickstart.md), [uso](user-guide.md), [Demo Day](demo-day.md). Evidencia Windows en `docs/evidence/hbt-cen-003b/windows/`. Sin commit ni push.

## Laboratorio — CB-RP-002

26/10/2026, Bolivia. Gate: manifiesto 9/9 y ocho Python de CB-RP-001 idénticos a la entrega aceptada. Respaldo de 185 archivos y SQLite privados; sin cambios en Pegazu. Añadidos análisis puro, coordinación canónica, persistencia v2, demo explícita y UI, con 43 casos adicionales: 319 passed / 6 skipped. Diez Python del alcance pasan Ruff/formato. La deuda global anterior se registra por separado.

Lectura real AAPL a 11:37:57 UTC, una barra; ejecución 4496aa8703254d43920902aca9e9c74b guardada. Reinicio Windows→WSL: Streamlit 2748→2889, sin jobs activos. Nuevo proceso recupera el documento exactamente; notas/casos/asociaciones/jobs intactos. Las acciones reales se hicieron mediante LaboratoryService/AnalysisStore, no se atribuyen a clicks de navegador. Un error de nombre de atributo en el helper de evidencia ocurrió después de guardar; se corrigió el helper y se recuperó esa misma ejecución sin duplicarla. No fue un fallo del producto.

La herramienta de navegador no expone ninguna superficie en la reanudación; el intento de control de Edge anterior fue detenido al no poder determinar su URL. No se eludió esa restricción. Capturas finales y QA visual quedan pendientes. Se conserva una toma inicial provisional de composición incompleta, excluida de evidencia visual aprobada.

El usuario autorizó después publicar únicamente en Centauro-Bridge. Se integran las entregas remotas Stage 2/3 y se conserva el contenido local. Evidencias antiguas no revisadas y archivos privados quedan fuera de la publicación.
