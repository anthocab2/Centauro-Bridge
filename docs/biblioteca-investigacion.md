# Implementación de la biblioteca de investigación

## Alcance del cambio

Implementación de la propuesta aprobada en el chat: navegación ampliada, biblioteca, registros exactos, procedencia, asistente con revisión, historial, notas/favoritos y comparación de series compatibles. Se mantiene Streamlit 1.66.1 y el acceso de escritorio Windows/WSL. No se reescribe ni modifica el motor, el lector canónico ni Application Core.

## Diseño

Fondo carbón, superficies oscuras, verde lima para acciones principales, tarjetas y panel de detalle. Se mantienen controles nativos, texto secundario con opacidad 1, foco visible y reglas de movimiento reducido. La referencia visual aportada orienta la composición; no se incrusta como interfaz ni se usa para fabricar evidencia.

## Responsabilidades

- `dashboard/library.py`: catálogo por destino/identidad, búsqueda, exportación exacta, cuaderno SQLite separado y comparación de cierres.
- `dashboard/inspector.py`: lectura de documentos restringida a IDs canónicos, reconstrucción/verificación mediante el lector existente y proyección de campos permitidos.
- `dashboard/app.py`: navegación, formularios, estados de sesión, biblioteca, presentación y descarga explícita.
- `dashboard/appearance.py`: presentación. No genera estados de conexión ni datos.

La biblioteca es un índice derivado de jobs de esta instalación. No mantiene otra copia persistente de cotizaciones. Los snapshots abiertos se guardan en memoria de sesión y se eliminan al cambiar el perfil. La identidad de grupo incluye el fingerprint del destino y la extracción: no mezcla una solicitud idéntica almacenada en otra base.

El inspector vuelve a reconstruir la evidencia, compara snapshot y barras con la lectura abierta y detecta cambios del run/ledger durante su operación. No admite un ID ajeno ni una consulta libre. La proyección omite campos inesperados, URLs y credenciales; no se denomina copia completa del documento BSON.

Los registros exactos se presentan como texto JSON para evitar que un visor JavaScript redondee enteros de 64 bits. CSV se genera directamente desde las barras, sin convertir previamente a un DataFrame. JSON conserva los números y referencias en bytes serializados. El gráfico y la comparación son vistas analíticas; no sustituyen los originales.

`research.sqlite3` se crea sólo al guardar notas. Usa escritura transaccional y control de versión para evitar sobrescribir otra sesión. El catálogo y los reportes no incorporan secretos. El cuaderno es privado y no se distribuye en el ZIP.

## Continuación

Quedan fuera de esta implementación: carpetas jerárquicas, vistas guardadas persistentes, reportes PDF, ingesta programada/cola, administración general de Atlas y pruebas con grandes volúmenes. La comparación requiere conjuntos reales adicionales; sólo se comprobó funcionalmente con muestras controladas. Estas capacidades no aparecen como botones ficticios en la interfaz.


## Ampliación posterior: CB-RP-001

Expedientes añade investigaciones persistentes y asociaciones a la biblioteca, sin reemplazar Notebook ni el comparador. Comparte research.sqlite3 mediante migración aditiva, con revisión optimista. El archivo ahora puede crearse al guardar una nota o el primer expediente. Mis datos incorpora Añadir a expediente y Expedientes permite reabrir notas/referencias tras reinicio. Esta ampliación no implementa CB-RP-002. Véase expedientes.md y validation.md para el resultado actual; las cifras anteriores describen la entrega Biblioteca.
