# Ejecución real del lanzador Windows — HBT-CEN-004

## Instalación y cadena observada

- Entrada: `Iniciar-Centauro-Bridge.cmd` en el checkout aprobado.
- Acceso creado: `C:\Users\antho\Desktop\Centauro Bridge.lnk`.
- Cadena: Windows ShellExecute → CMD → `wsl.exe --distribution Ubuntu-24.04` → `scripts/abrir_centauro_wsl.sh` → `.venv/bin/python -B scripts/start_dashboard.py` → Streamlit.
- Escucha: `127.0.0.1:8504`; estado: `/mnt/c/Users/antho/AppData/Local/CentauroBridge`.
- Relanzamiento final observado: lanzador Linux PID 6443, Streamlit PID 6450. PID son evidencia histórica, no instrucciones para detener procesos en el futuro.
- HTTP `/_stcore/health`: 200 tras el relanzamiento. Los comandos y jobs observados están en los JSON de runtime.

La invocación se hizo desde terminal mediante ShellExecute del CMD y del acceso directo. Es la ruta de apertura del archivo; **no se afirma haber observado un gesto físico de doble clic**. El helper espera salud y pide a Windows abrir el navegador predeterminado. La captura de UI se realizó en el navegador integrado; no prueba por sí sola la pestaña automática de Chrome.

## Incidencias encontradas y corregidas

1. El CMD no preservaba claramente el código de salida después de `pause`. Ahora conserva el resultado de WSL y lo devuelve.
2. El helper del navegador podía devolver éxito tras un error o timeout de PowerShell. Ahora devuelve 1 y muestra la URL para apertura manual.
3. Con vigilancia automática de archivos, el primer servidor respondió inicialmente y después dejó de responder dentro de 3 segundos. Se observó espera `p9_client_rpc` sobre el montaje Windows de WSL. Se recuperó la opción `--server.fileWatcherType none` del servidor anterior funcional; el arranque corregido, los sondeos y las lecturas posteriores respondieron. Es evidencia de la corrección aplicada, no una auditoría general de WSL.
4. Al detener el servidor quedaron sockets `TIME_WAIT`; la prueba de puerto simple podía informar ocupado sin listener. Las comprobaciones Linux usan `SO_REUSEADDR`, igualando la condición de reinicio del servidor. Un listener activo sigue rechazando el nuevo bind. Una regresión de sockets reales cubre ambos casos.

No se instalaron dependencias, no se alteró `.streamlit/config.toml`, no se leyó un `.env` desde el lanzador y no se inició ningún job al abrirlo.

## Pruebas realizadas

| Caso | Resultado |
| --- | --- |
| Segundo CMD con servidor activo | Salida 2 y aviso de puerto ocupado |
| Conservación del proceso en el segundo arranque | PID 6450 siguió activo; no se mató otro proceso |
| Jobs antes/después de relanzar | Los mismos dos jobs `new/verified` y `reused/verified` |
| Credenciales tras reinicio | UI mostró **Sin configurar**, campos protegidos vacíos; reactivadas privadamente después |
| Lectura tras reinicio | Job reutilizado abrió 1 barra real con integridad verificada |
| Redacción de errores del helper | Tests de no salud, fallo de Windows y timeout aprobados |
| Estado persistente | Misma ruta, sin archivos de estado reemplazados |

La parada se realizó con SIGINT únicamente al PID Streamlit identificado y tras comprobar cero trabajos activos. No se probaron mediante UI nativa Ctrl+C ni el botón X de la ventana Windows. Para la demostración se recomienda cierre controlado y comprobar que el puerto queda libre antes de relanzar. La consola y el servidor final se dejan abiertos; no se cierran procesos ajenos.

## Límites del arranque

El acceso directo es local a este PC. Otro equipo requiere WSL Ubuntu-24.04 y un entorno Linux del proyecto. El ZIP no contiene ese runtime. La disponibilidad de Atlas y Massive sigue dependiendo de red, permisos y servicio. La función de apertura de navegador da una salida manual si Windows no acepta la solicitud; no descarga otro navegador ni cambia asociaciones del sistema.
