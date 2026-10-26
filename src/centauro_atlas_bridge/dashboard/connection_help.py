"""User guidance and an allowlisted view of diagnostic evidence."""

from centauro_atlas_bridge.application.diagnostics import EXCEPTION_TYPES

CONNECTION_HELP = """
**Massive · API key**

Abre el Dashboard de Massive y busca tu API key. El prototipo consulta barras diarias
de acciones (Stocks). Copia la clave en el campo protegido o introdúcela al arrancar.
[Guía oficial de Massive](https://massive.com/docs/rest/quickstart).

**Atlas · URI de conexión**

Selecciona tu proyecto y clúster. En Connect → Drivers, elige Python y usa la plantilla
oficial con el usuario de base de datos y su contraseña. Conserva las opciones oficiales.
El usuario debe tener acceso a la base seleccionada y la red de la aplicación debe estar
permitida. [Conectar una aplicación](https://www.mongodb.com/docs/atlas/driver-connection/).

**Antes de extraer**

Activa el perfil, comprueba el ping de Atlas y prueba un día terminado en Massive.
Un ping no comprueba lectura ni escritura. Una solicitud aceptada tampoco está terminada:
espera «Verificada» y abre sus datos. Una comprobación del proveedor confirma esa operación;
el plan exacto se consulta en tu cuenta. No compartas las claves ni la URI en capturas.
"""

STAGE_LABELS = {
    "atlas_client_create": "Preparación del cliente Atlas",
    "atlas_checkpoint_read": "Lectura del checkpoint en Atlas",
    "atlas_run_read": "Lectura del registro de extracción en Atlas",
    "extractor": "Ejecución del extractor",
    "atlas_verification": "Verificación de la evidencia en Atlas",
    "atlas_ping": "Ping de Atlas",
    "massive_probe": "Comprobación acotada de Massive",
}
SIGNAL_LABELS = {
    "ssl_tlsv1_alert_internal_error": "Alerta TLS interna comunicada por el controlador",
    "ssl_certificate_verify_failed": "Marcador de fallo de verificación de certificado",
}


def diagnostic_rows(details: dict) -> list[str]:
    """Never display arbitrary stored text, addresses, or exception messages."""
    rows = []
    stage = details.get("stage")
    if isinstance(stage, str) and stage in STAGE_LABELS:
        rows.append("Operación: " + STAGE_LABELS[stage])
    kind = details.get("exception_type")
    if isinstance(kind, str) and kind in EXCEPTION_TYPES:
        rows.append("Tipo registrado: " + kind)
    causes = details.get("cause_types")
    if isinstance(causes, list):
        known = list(
            dict.fromkeys(
                kind
                for kind in causes[:12]
                if isinstance(kind, str) and kind in EXCEPTION_TYPES
            )
        )
        if known:
            rows.append("Tipos asociados: " + ", ".join(known))
    if type(details.get("timeout")) is bool:
        rows.append(
            "Tiempo de espera agotado: " + ("sí" if details["timeout"] else "no")
        )
    signals = details.get("signals")
    if isinstance(signals, list):
        for signal in dict.fromkeys(s for s in signals[:12] if isinstance(s, str)):
            if signal in SIGNAL_LABELS:
                rows.append("Señal: " + SIGNAL_LABELS[signal])
    return rows
