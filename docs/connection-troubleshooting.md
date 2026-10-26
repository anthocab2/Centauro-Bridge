# Conexiones: localizar el fallo y aplicar una corrección

## Incidencia que motiva esta mejora

El 24 de octubre de 2026 hubo un ping Atlas satisfactorio con perfil activo, dos trabajos fallidos en preparing y un ping posterior fallido. Massive respondió al sondeo separado. La entrada privada ya estaba completada. El informe original permanece en real-integration-validation.md; no se modifica su resultado retroactivamente.

El adaptador consulta el checkpoint y el registro de extracción en Atlas antes de ejecutar Massive. La versión anterior reducía distintos errores a connection, perdiendo la clase y la operación concreta. La mejora conserva el código público para compatibilidad y añade información limitada a valores conocidos. No modifica timeouts, TLS, permisos, clientes ni persistencia canónica.

## Qué mirar en el resultado nuevo

| Campo de diagnóstico | Cómo interpretarlo |
| --- | --- |
| stage | Operación concreta: cliente, checkpoint, run, extractor, verificación o comprobación |
| exception_type | Clase conocida observada; unknown si no está admitida |
| cause_types | Clases conocidas en errores asociados; sin mensajes ni direcciones |
| timeout | Indicador observado, cuando está disponible; no identifica por sí solo el origen |
| signals | Marcadores fijos del controlador, como una alerta TLS; son indicios, no una causa raíz demostrada |

El diagnóstico no incluye el texto completo de la excepción, URI, hosts, claves, cuerpos de respuestas ni trazas. Se muestra mediante una lista de valores permitidos, incluso cuando procede de un estado guardado.

## Procedimiento acotado para Codex

1. Comprueba que los dos trabajos fallidos han terminado y conserva el estado. Aplica la corrección en el checkout actual sin sobrescribir cambios locales. Las rutas, perfiles e identidades no se reinician.
2. Conserva el perfil activo si sigue disponible. El nuevo lanzador y Usar perfil local facilitan los arranques posteriores; no necesitan sustituir una sesión válida sólo para diagnosticar.
3. Ejecuta una reanudación instrumentada del flujo real. Si falla, recoge el diagnóstico nuevo con hora UTC, etapa y clase. Si funciona, comprueba result.mode. Si no acredita new, conserva su resultado y utiliza otra ventana breve todavía no extraída para completar la prueba de extracción nueva, sin borrar datos ni checkpoints. Después continúa con lectura y reutilización.
4. Corrige la causa que esa evidencia permita sostener. No repitas el mismo intento sin un cambio o una observación que aporte información.

| Evidencia concreta | Corrección proporcionada |
| --- | --- |
| Rechazo de autenticación identificado | Comprobar usuario DB, opciones y credencial por el mecanismo privado. No atribuirlo a red sin evidencia. |
| Operación denegada, código 13 | Revisar permiso sobre la base/colección de esa operación; conservar privilegios acotados. |
| Error de resolución confirmado | Contrastar DNS y plantilla oficial. Si cambia SRV por estándar, registrar el efecto en la huella; no forzar la coincidencia con un trabajo anterior. |
| Error de certificado identificado | Revisar identidad, CA y reloj pertinentes; mantener validación de nombre y certificado. |
| Alerta TLS o selección de servidor | Localizar el fallo de esa conexión con evidencia del runtime. No concluir automáticamente que falta una IP o que TLS 1.2 es la solución. |
| Timeout sin causa más específica | Contrastar etapa, opciones y conectividad de esa ejecución. No aumentar valores por rutina. |
| Fallo Massive 401/403/429 | Separar credencial, acceso a la operación y límite temporal. Consultar la cuenta; no deducir el plan exacto. |

Si se verifica que una /32 es incorrecta, corrige únicamente el acceso autorizado para el runtime pertinente. Las IP de reflexión HTTP no acreditan por sí solas el origen de un socket Atlas. No se amplían rangos ni se desactiva seguridad para completar la demostración. Una restricción de las herramientas debe tramitarse mediante sus mecanismos de aprobación, sin evadirla.

Atlas Free no permite descargar los logs de base de datos ni ver Database Access History [1]. No hagas depender esta incidencia de esos registros ni de contratar un nivel superior. El Activity Feed de administración no sustituye una prueba del tráfico de la aplicación.

## Clientes y límites de esta corrección

El ping y el motor crean clientes diferentes. El motor existente abre y cierra clientes en distintas operaciones. Esto aumenta las ocasiones en que debe negociarse una conexión, pero no demuestra por sí solo la causa de los fallos observados. Los pools reducen la creación repetida de conexiones [2]; cambiar ahora todo el ciclo de vida del motor requeriría su propia evidencia y pruebas. Esta entrega no hace ese cambio.

La corrección está preparada para identificar mejor un error real y facilitar la configuración local. Las pruebas sin servicios no acreditan que la conexión Windows con Atlas ya funcione. El cierre sigue exigiendo new → lectura canónica → reused con servicios reales.

## Fuentes

1. [Atlas Free Cluster Limits](https://www.mongodb.com/docs/atlas/reference/free-shared-limitations/).
2. [PyMongo Connection Pools](https://www.mongodb.com/docs/languages/python/pymongo-driver/current/connect/connection-options/connection-pools/).
3. [Errores PyMongo](https://pymongo.readthedocs.io/en/4.17.0/api/pymongo/errors.html).
4. [Atlas: problemas de conexión](https://www.mongodb.com/docs/atlas/troubleshoot-connection/).

Evidencia del proyecto: evidence/live-validation-2026-10-24.json, application/adapter.py, application/diagnostics.py, application/connections.py, atlas/client.py y application/worker.py.

## Resultado real Windows posterior a aplicar esta corrección

El 24 de octubre se obtuvieron `atlas_checkpoint_read` y, después del cambio de red, `atlas_run_read`, ambos con `AutoReconnect`, `SSLError`, `timeout=false` y `ssl_tlsv1_alert_internal_error`. Una lectura del checkpoint sí terminó en el segundo trabajo. Las comprobaciones sin credenciales y con Schannel también observaron intermitencia. Las dos direcciones obtenidas mediante `whatsmyuri` en conexiones exitosas ya estaban autorizadas; no se conoce el egreso de las fallidas. No se ha demostrado una causa raíz ni se modificó la ACL por conjetura. El [informe para revisión](connection-support.md) reúne el siguiente paso concreto sin depender de logs no disponibles en Free.
