# Guía de uso — Biblioteca y Expedientes

## 1. Abrir y conectar

Abra **Centauro Bridge** desde el escritorio. El destino local es `http://127.0.0.1:8504/`; el proceso corre en Ubuntu-24.04/WSL con la `.venv` existente. Conserve abierto el servidor. El arranque no realiza peticiones a Massive ni inicia trabajos por sí solo.

En **Conexiones**, use el perfil `mvp`, alias `atlas-mvp`, base `centauro_bridge_mvp` y plan declarado `unknown`. Introduzca privadamente la credencial de Massive y la URI completa del clúster existente. Pulse **Activar perfil en esta sesión**. Formato válido no significa conexión comprobada.

Puede comprobar ping de Atlas y una operación acotada de Massive desde esa sección. El ping no prueba escritura. La prueba Massive consulta un día con límite 1, sin almacenar. El plan comercial no se deduce del resultado. Si vuelve a Conexiones con un perfil activo, dejar sus campos secretos vacíos conserva la credencial de esa sesión; escribir otra la reemplaza sólo al activar. Cambiar el perfil limpia las lecturas y la revisión pendiente para evitar mezclar destinos.

## 2. Inicio

Muestra conjuntos registrados, trabajos verificados y reutilizaciones verificadas según el historial local. Un conjunto puede tener varios trabajos. **Abrir Mis datos** lleva al conjunto reciente; **Preparar una extracción** abre el asistente; **Actividad** permite consultar el historial.

Los contadores de Inicio no afirman que Atlas responda en ese momento ni convierten documentos en barras. La comprobación actual se realiza al abrir datos.

## 3. Mis datos

Busque por activo, fechas en formato `AAAA-MM-DD`, proveedor, destino, nombre o etiquetas. Puede limitar a trabajos verificados al finalizar o favoritos, y por destino cuando haya varios. La selección muestra un conjunto por pareja extracción/destino; reutilizaciones del mismo conjunto no crean tarjetas duplicadas.

**Verificar y abrir datos** consulta Atlas con el perfil original, verifica la evidencia canónica y reconstruye sus barras. Necesita el perfil correspondiente y que no haya un trabajador activo. Una falla no deja visible el snapshot anterior como resultado recién verificado. No inicia extracciones ni cambia documentos.

El detalle muestra registros, páginas, duplicados exactos y fecha de verificación sólo cuando se dispone de una lectura. Antes de eso aparecen pendientes de lectura, no ceros inventados. Para ver los intentos asociados use **Ver trabajos asociados**.

## 4. Gráfico, registros y procedencia

El filtro UTC se comparte entre el gráfico, la tabla, el inspector y las descargas. El gráfico incluye precio, volumen y eje temporal. Una única barra conserva una sola fecha observada; una extracción vacía se distingue de un filtro sin resultados.

En **Registros exactos**, la tabla es una vista resumida. Seleccione una observación en **Inspeccionar registro** para consultar sus valores completos como texto JSON, sin conversión del visor a números JavaScript. Incluye `timestamp_utc`, `open`, `high`, `low`, `close`, `volume` y páginas de origen. No se agrega redondeo a los números reconstruidos por el lector; eso no implica precisión adicional a la suministrada por el proveedor.

**Descargar registros CSV** exporta sólo la selección, con ticker, UTC, OHLCV, ajuste, proveedor, extracción y páginas. **Descargar datos y procedencia JSON** añade solicitud, filtro, snapshot, destino identificado, fecha de lectura y capturas canónicas. Una extracción vacía permite exportar encabezados/metadatos con cero registros. Las exportaciones no contienen credenciales ni notas privadas.

En **Procedencia**, consulte identidades y hashes. **Documento canónico en Atlas** permite elegir únicamente IDs de esa extracción. **Consultar documento en Atlas** vuelve a verificar la evidencia y exige que coincida con el snapshot abierto. La vista incluye campos seleccionados de mercado/procedencia y sus valores originales; omite campos no admitidos, URLs de paginación y autenticación. Si la evidencia cambió, vuelva a abrir el conjunto. No permite consultar otros proyectos, editar ni borrar documentos.

## 5. Cuaderno local

En el conjunto, despliegue **Nombre, etiquetas y notas de investigación**. Puede guardar un nombre, etiquetas, nota y favorito. Pulse **Guardar notas** explícitamente. Se almacenan en `%LOCALAPPDATA%\CentauroBridge\research.sqlite3`, separados de trabajos y cotizaciones. No escriba claves ni contraseñas en las notas.

El nombre y las etiquetas se incorporan a la búsqueda; las notas aparecen también en Investigación. El guardado comprueba versiones para no sustituir silenciosamente una edición de otra sesión. Si detecta un conflicto, recargue la página y revise la nota actual antes de guardar. El ZIP de código excluye este archivo privado; para trasladar el cuaderno se necesita una copia privada aparte.

## 6. Nueva extracción

1. Elija activo, fechas inicial/final y ajuste. Esta vista solicita barras diarias y días completos anteriores a hoy UTC.
2. Pulse **Revisar solicitud**. Esto valida y prepara una revisión; no envía ningún trabajo.
3. Revise activo, periodo, destino y ajuste. Si existe una solicitud verificada idéntica, verá el aviso y un enlace al conjunto existente.
4. Pulse **Iniciar extracción** para enviar la revisión mostrada. Si cambió los campos, vuelva a pulsar **Revisar solicitud** antes de iniciar: se envía la revisión, no valores sin revisar.
5. Consulte **Actualizar estado** o **Actividad**. `accepted` significa recepción, no finalización. Espere ejecución/almacenamiento completos y verificación satisfactoria.

El core decide si puede reutilizar; el aviso previo no garantiza la reutilización. El formulario queda consumido para impedir dobles envíos. **Preparar otra solicitud** habilita otro intento explícito sólo cuando corresponde. Ante inicio incierto, consulte su estado antes de preparar otro. La instalación admite un trabajador, sin cola.

## 7. Actividad y reanudación

Filtre por estado y seleccione un trabajo. Consulte ejecución, almacenamiento, verificación, tipo, fechas, solicitud y diagnóstico seguro. **Ver conjunto en Mis datos** abre su referencia sin hacer una extracción.

Para un trabajo fallido/interrumpido, active su perfil original y use **Reanudar con un nuevo trabajo**. Si el envío anterior ya consumió el formulario, **Preparar reanudación** crea un nuevo token de envío. La reanudación conserva las reglas del core; no equivale a reutilización. No elimine jobs ni checkpoints para forzar un resultado.

## 8. Investigación

Abra y verifique al menos dos conjuntos distintos desde Mis datos en la misma sesión. Investigación permite comparar hasta cuatro, con el mismo proveedor y ajuste. Se usan sólo instantes UTC comunes; no se rellenan huecos. **Base 100** normaliza cada serie desde su primer cierre común. Se rechaza una base cero. Con un único instante se advierte que no se observa evolución temporal.

La comparación es análisis derivado en punto flotante, no una edición de las barras. Puede descargar su tabla CSV y consultar las referencias de sus snapshots. Actualmente el MVP real sólo tiene un conjunto; por eso la interfaz pide otro. Las reutilizaciones del mismo conjunto no se cuentan como dos series.

## 9. Expedientes persistentes

Un expediente reúne una pregunta, notas y hasta cuatro referencias a conjuntos, con identidad propia. No copia cotizaciones y no depende del nombre del activo para identificar los datos.

### Crear y guardar

Abra **Expedientes → Crear expediente**. Nombre obligatorio de 1–100 caracteres, objetivo obligatorio de 1–1200 y notas opcionales hasta 4000. Puede guardar un expediente vacío. Un error conserva el borrador y explica el campo inválido. Use texto sencillo; los campos rechazan URLs, HTML ejecutable, controles y patrones de credenciales. No son un almacén de secretos.

El selector **Expediente guardado** incluye activos y archivados. Edite nombre, objetivo, notas o estado y pulse **Guardar expediente**. El guardado es explícito; guarde antes de navegar o cambiar asociaciones. **Reabrir versión guardada** descarta el borrador local y vuelve a cargar disco.

Si otra pestaña cambió el expediente, el guardado rechaza la revisión antigua y conserva el borrador. Copie los cambios que quiera retener, reabra la versión guardada y concilie el contenido antes de guardar. No se sobrescribe silenciosamente otra edición.

### Vincular y abrir

En **Mis datos**, seleccione el conjunto y despliegue **Añadir a expediente**. Elija un expediente activo y pulse **Verificar y vincular al expediente**. Requiere el perfil original, un trabajo verificado y una lectura canónica válida. La quinta asociación se rechaza; una asociación idéntica no se duplica. El mismo conjunto puede aparecer en otros expedientes.

De vuelta en Expedientes, **Abrir y verificar datos** hace una lectura nueva y muestra barras, gráfico y procedencia con los componentes existentes. “Verificado en esta apertura” describe ese snapshot y su hora; no es un monitor permanente. Navegar fuera, cambiar perfil o reabrir limpia esa condición. Si la lectura falla o la referencia desaparece del catálogo, se retira la previsualización anterior.

Estados explícitos: **No disponible** si falta del catálogo local; **Otro destino** si el perfil pertenece a otra huella; **No verificado** sin perfil/trabajo compatible o sin lectura nueva; **Inaccesible** cuando falla la consulta. La referencia y las notas se conservan. No cambie el alias del perfil para forzar coincidencias.

**Desvincular del expediente** quita únicamente esa relación, sin borrar el dataset ni los jobs. Para archivar, cambie Estado y guarde; reactive de igual forma para añadir referencias. No existe borrado destructivo de expedientes.

### Reabrir y exportar

Después de cerrar y arrancar desde Windows, vuelva a Expedientes y seleccione el caso: nombre, objetivo, notas, estado y asociaciones se recuperan de `research.sqlite3`. Las credenciales son de sesión: reactívelas en Conexiones para comprobar Atlas. La verificación histórica no se reutiliza como prueba actual.

**Exportar referencias JSON** entrega una representación estable de identidades, revisión, fechas, estado y metadatos de las referencias. Omite todo nombre/objetivo/nota libre, barras, credenciales y configuración. Es una exportación de procedencia, no una copia de recuperación ni una función de importación. Para respaldo completo del cuaderno, conserve una copia privada consistente de `research.sqlite3` con la aplicación cerrada.

## 10. Ejemplo, cierre y límites

**Explorar datos de prueba** abre una serie DEMO sintética claramente identificada. No demuestra una conexión ni se incorpora a la biblioteca real. Sus archivos descargados llevan prefijo DEMO.

Cerrar/reiniciar conserva trabajos, expedientes y notas, pero pierde las credenciales y snapshots de sesión. Reactívelos y vuelva a verificar. No sobrescriba la `.venv` Linux desde Windows. Para detener el servidor use Ctrl+C cuando no haya trabajos activos.

Pendientes: prueba de grandes volúmenes, zoom nativo al 200 % y movimiento reducido activado. La app mantiene reglas CSS para esa preferencia; una regla declarada no demuestra que se haya activado en el navegador. La comparación real con varias extracciones no se ejecutó porque sólo existe un conjunto; su lógica y errores se comprobaron con fixtures controlados.

## Laboratorio — CB-RP-002

Desde Expedientes pulse **Abrir Laboratorio**, o use Laboratorio en la navegación. Elija un expediente activo y entre uno y cuatro datasets ya vinculados. Seleccione fechas de sesión ET. Active el perfil original en Conexiones y pulse **Calcular análisis**: cada serie se relee y verifica. No inicia una extracción.

Revise N, cobertura y advertencias antes de interpretar métricas. Se usan sólo fechas comunes, sin relleno. **No calculable** significa datos insuficientes. El AAPL real actual tiene una barra; la demo separada muestra dos series sintéticas con varios cierres.

El gráfico y la tabla presentan la misma base 100, retornos y drawdowns. Abra Metodología para ver fórmulas, referencias y parámetros. Descargue métricas CSV, curvas CSV o JSON técnico, sin notas privadas ni credenciales.

Pulse **Guardar análisis** para conservar esa ejecución. Puede reabrirla desde Historial incluso después de reiniciar y sin perfil. Se marca **Histórico, requiere revalidar**. Para comprobar Atlas otra vez debe calcular un análisis nuevo. Si cambió una asociación o revisión, recargue el expediente y vuelva a calcular; no fuerce el guardado antiguo.

**Ver demo de dos series sintéticas** no consulta Atlas ni guarda resultados en expedientes reales. **Volver a mis expedientes** sale de la demo. El máximo es 100 ejecuciones por expediente; ninguna se borra automáticamente. Contratos y límites en [Laboratorio](laboratorio.md).
