# Identidad visual — HBT-CEN-002-UI

La dirección «Bosque» procede del paquete `Centauro-Bridge-Identidad-UI.zip` facilitado por el usuario. Su HTML es una maqueta de referencia con 22 observaciones sintéticas; no es la aplicación ni evidencia de conexiones. La implementación mantiene Streamlit y la demo existente de diez barras. No se trasladan sus datos ni estados ficticios a los trabajos reales.

## Propósito

Centauro Bridge conecta un extractor Massive con Atlas, trabajos persistentes, recuperación y lectura canónica. Esta fase hace ese recorrido más comprensible: preparar una solicitud, consultar qué ocurrió y explorar las barras que efectivamente se leyeron. La identidad busca facilitar investigación y demostraciones conservando el origen y el contexto de los datos. No atribuye rentabilidad ni valida estrategias de trading.

## Decisiones de presentación

| Elemento | Aplicación |
| --- | --- |
| Acento | `#79AE60`, símbolo, acción principal, selección y precio ascendente |
| Verde bosque | `#2B3A27`, superficie detrás del símbolo en la barra lateral |
| Fondo y superficies | `#0D1511`, `#111B15`, `#14201A`, `#1A2A20` |
| Texto y contexto | `#EEF3EA` y `#A8B5A4`; fuente de sistema, base de 16 px |
| Acción principal | Fondo verde y texto `#10170D`, incluidos los botones de envío de formularios |
| Precio y volumen | Velas ascendentes verdes, descendentes beige `#B5A38A`; volumen gris verdoso; etiquetas, ejes y tooltips claros |
| Estados | Texto explícito y avisos nativos de Streamlit; verde de marca no equivale a éxito operativo |

El PNG original del centauro se conserva sin alterar. Es un concepto rasterizado generado, no un máster vectorial. Una máscara CSS usa su canal alfa y aplica el verde de marca; no se generan ni editan píxeles. `appearance.py` resuelve el recurso mediante `importlib.resources`, con independencia del directorio actual. El PNG también se incluye en el wheel comprobado. El favicon reutiliza el recurso; no se afirma haber diseñado una versión vectorial para tamaños pequeños.

Se emplean controles y tema nativos. El CSS adicional se concentra en `appearance.py`: marca, espaciado, superficies identificadas por claves propias, texto de botones principales, captions, métricas y foco visible. No se incrusta el DOM de la maqueta. Los pocos selectores específicos de Streamlit deben revisarse al actualizar esa dependencia.

`design-tokens-reference.json` conserva los tokens originales aportados como referencia. La aplicación adopta base tipográfica nativa de 16 px en lugar de los 14 px de la maqueta, y conserva los componentes de Streamlit; ese archivo no configura automáticamente el tema.

## Tres vistas y datos

Conexiones agrupa credenciales en tarjetas de origen y destino. Activar un perfil sigue siendo validación de formato, el ping sólo evidencia conexión y la prueba Massive sólo acredita su operación acotada. No se muestran permisos ni capacidades satisfactorios sin evidencia. Las comprobaciones existentes exponen su fecha cuando está disponible.

Extracciones conserva formulario, historial, detalle y estados separados de ejecución, almacenamiento y verificación. No cambia tokens de envío, inicio incierto, bloqueo ni reanudación. Las vistas incluyen una ayuda nativa que puede cerrarse con Escape.

Datos prioriza activo, solicitud, origen, selección UTC y total de barras leídas. El usuario puede alternar **Velas / Línea**; línea usa los cierres del mismo DataFrame que la tabla y el volumen. Los filtros no rellenan huecos ni modifican los valores. Un intervalo sin observaciones muestra cero seleccionadas y mantiene el total leído; una extracción vacía válida explica que el total es cero. Antes de una lectura no se inventa un conteo.

La referencia de extracción, snapshot, fingerprint, capturas y explicación de `bar_count=null` se conservan en **Referencia y capturas canónicas**. La integridad se atribuye al instante de lectura. La demo permanece identificada como sintética y muestra su procedencia local.

## Alcance y evidencia

Los cambios funcionales se limitan a presentación y elección de tipo de gráfico. El lector, el motor, el coordinador, la sesión de envío, el bloqueo y el estado persistente permanecen sin cambios respecto a `a409fa0`. No se modifican las opciones locales de servidor, CORS, XSRF ni telemetría. No se añaden dependencias ni se cambia `uv.lock`.

La [validación](validation.md) distingue pruebas automáticas, revisión visual de la aplicación y la revisión del HTML aportada en el paquete. La integración real Massive + Atlas sigue pendiente. No hay certificación integral de accesibilidad ni validación en dispositivos físicos; el contraste, foco y reflujo revisados no equivalen a una auditoría WCAG completa.

Referencias técnicas: [tema de Streamlit](https://docs.streamlit.io/develop/api-reference/configuration/config.toml) y [gráficos Plotly en Streamlit](https://docs.streamlit.io/develop/api-reference/charts/st.plotly_chart). El tema nativo se complementa con `theme=None` en el gráfico para respetar su paleta explícita.
