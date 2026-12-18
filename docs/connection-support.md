# Conectividad TLS — informe para revisión de red/Atlas

No contiene credenciales, URI, hosts privados ni direcciones IP. No se ha enviado a terceros.

## Incidencia reproducida

24 de octubre de 2026, Windows build 26200, CPython 3.11.15 / OpenSSL 3.5.7, PyMongo 4.17.0. Destino: clúster Atlas Free MongoDB 8.0.34, tres nodos, AWS us-east-1. No se solicita cambio de plan.

Un ping autenticado respondió a las 16:57:15 UTC. La reanudación de la aplicación falló a las 16:57:46 UTC en `atlas_checkpoint_read`; tras el cambio de red comunicado por el usuario, la siguiente leyó el checkpoint y falló a las 17:03:20 UTC en `atlas_run_read`. Ambos diagnósticos: `AutoReconnect`, causa `SSLError`, `timeout=false`, marcador `TLSV1_ALERT_INTERNAL_ERROR`. Sin rechazo de credenciales ni error de certificado observado en esos trabajos.

Una comprobación directa sin credenciales resolvió DNS y conectó TCP en los tres nodos. TLS 1.3 validado funcionó en unos intentos y falló en otros. El comportamiento apareció también con Schannel nativo de Windows; su `AuthenticationException` pertenece a la negociación TLS, no es un rechazo del usuario de MongoDB. Los nodos que respondieron variaron entre comprobaciones.

`whatsmyuri` obtuvo dos direcciones públicas distintas en conexiones que sí se abrieron, antes y después del cambio de red informado. Ambas coincidían con las dos /32 ya activas en Atlas. No se conoce la dirección de salida de las conexiones rechazadas. El aviso del portal sobre su IP actual no acredita el egreso del runtime. Se conservaron todas las reglas; no se abrió un rango amplio.

## Revisión solicitada

Localizar por qué algunas negociaciones TLS de este PC hacia los nodos oficiales del clúster, TCP 27017, reciben una alerta interna mientras otras funcionan. Contrastar ruta/NAT y posible filtrado o inspección, así como el servicio de entrada de Atlas. Obtener evidencia antes de atribuirlo a ACL, versión TLS o credencial. El usuario puede aportar privadamente los hosts de Connect → Drivers y las /32 existentes; no deben añadirse al ZIP público.

Atlas Free no ofrece descarga de logs de DB ni Database Access History. No se solicita ninguno de esos recursos. El cambio de red ya se probó; repetir la misma extracción sin un cambio observado no resuelve la incidencia.

## Evidencia adjunta

`evidence/hbt-cen-003b/windows/`: diagnósticos de los trabajos, comparación TLS Python/Schannel, `hello`, `whatsmyuri` sanitizado y entorno. El informe completo de aquella entrega se identifica como `real-integration-validation.md`; ese archivo no está presente en esta copia pública.

Referencias primarias consultadas: [solución de problemas Atlas](https://www.mongodb.com/docs/atlas/troubleshoot-connection/), [whatsmyuri](https://www.mongodb.com/docs/manual/reference/command/whatsmyuri/) y [límites Free](https://www.mongodb.com/docs/atlas/reference/free-shared-limitations/). Su contenido general no identifica por sí solo la causa de esta instalación.
