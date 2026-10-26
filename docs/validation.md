# Validación — CB-RP-002 Laboratorio

26/10/2026. Checkout Windows; runtime y pruebas en Ubuntu-24.04/WSL, CPython 3.11.16, Streamlit 1.66.1. Entrega anterior aceptada CB-RP-001: 276/6, conservada completa en docs/history/pre-cb-rp-002-validation.md. Los resultados actuales no se atribuyen a aquella entrega.

## Alcance y conservación

Gate: manifiesto del encargo 9/9 y ocho archivos Python aceptados iguales a su ZIP. Respaldo inicial de 185 archivos y SQLite privados. Nuevos módulos de análisis puro, servicio/persistencia, demo y UI; integración mínima en CaseStore, cases.py y app.py. No se modificó motor, lector, perfiles, seguridad ni Pegazu. La publicación Git fue autorizada posteriormente por el usuario; reemplaza la prohibición anterior para esta publicación.

## Pruebas automáticas

| Comando | Resultado observado |
| --- | --- |
| `.venv/bin/python -m pytest -q -ra` | **319 passed, 6 skipped in 90.00s**, salida 0 |
| Ruff sobre diez Python de CB-RP-002 | Aprobado |
| Formato sobre esos diez Python | Aprobado |
| `ruff check .` | Salida 1: F401, SIM101 y BLE001 previos en centauro_diagnostico_tls.py |
| `ruff format --check .` | Salida 1: 32 archivos; el adicional frente a los 31 del informe anterior es docs/expedientes.md, ya existente al iniciar CB-RP-002 |
| `git diff --check` | Aprobado antes del cierre; comprobación final adjunta |

Logs en evidence/cb-rp-002/. Wrapper pytest: 92.12s; 90.00s es tiempo de pytest. Las seis integraciones heredadas requieren CENTAURO_REAL_ATLAS=1/base dedicada y permanecen omitidas, no aprobadas. No se relajaron pruebas. No se volvió a ejecutar toda la suite por cambios posteriores exclusivamente documentales.

43 casos nuevos, contando parametrizaciones: cálculos conocidos, constante/ascenso/descenso, 0/1/2 observaciones, cierres inválidos, overflow, timestamps/desorden/duplicados, sesión ET/DST, fechas fuera de rango, intersecciones de 2–4 series, ausencia de solapamiento, cobertura, identidades/fingerprint, pureza, exportaciones, errores y límites. Servicio: una lectura nueva por referencia, snapshot/capturas cambiados, conflictos antes/después de lectura y guardado, archivo/perfil ausente, historial/tampering, doble Save y nuevas ejecuciones. UI AppTest: cálculo sólo por acción, demo no guardable, chart/table del mismo resultado, errores, navegación e historial sin perfil.

## Persistencia y prueba real

Caso existente 31c082ac1e2a44988593d943d1a7c1c3, revisión 3, una referencia AAPL/2026-10-23. Lectura autenticada por el lector canónico a **2026-10-26T11:37:57.729960+00:00**. Se calcularon y guardaron resultados mediante LaboratoryService/AnalysisStore del producto, ejecutados por un helper local. Esto acredita servicio y persistencia, no una operación final desde el navegador.

analysis_run_id: `4496aa8703254d43920902aca9e9c74b`. Fingerprint: `18ef0cad3bab7277d43668693cf33991dc0a3d2085e2a724a2b2e69aabfc8fe7`. Una observación alineada, base 100; retorno acumulado, volatilidad y drawdown máximo null con insufficient_observations. No se atribuyen métricas de evolución ni comparación real a esta barra.

Se detuvo sólo el servidor de este checkout sin trabajos activos y se inició el lanzador Windows existente. Streamlit **2748→2889**. Un nuevo proceso abrió el mismo análisis después del reinicio: documento idéntico, lectura histórica conservada y sin red en la reapertura. `real-report.json`, `real-reopen.json`, analysis-before/after-restart.json y runtime-before/after-restart.json documentan la secuencia. annotations, research_cases, research_case_datasets y los dos jobs son iguales al respaldo anterior. La migración real añade analysis_runs y pasa research_schema de 1 a 2.

Un fallo de atributo en el helper de informe ocurrió después del guardado correcto. Se corrigió únicamente el helper; se recuperó la misma ejecución y no se repitió el cálculo. No se oculta como éxito del primer helper ni se atribuye al producto.

La fixture de migración conserva una anotación/favorito y PRAGMA user_version=7, prueba repetición y reapertura en un subproceso. Esa fixture no es el estado real del PC. No se ejecutó extracción nueva, petición Massive, modificación de Atlas o cambio de credenciales.

## Demo sintética

DEMO-A 100,110,99 y DEMO-B 100,100,100; tres fechas comunes. Resultado A: −1 % acumulado, −10 % drawdown, 224.499443… % volatilidad anualizada. B: cero para las tres métricas. JSON/CSV se generan desde el mismo módulo de cálculo. Rotulado source_kind=synthetic_demo, sin expediente ni persistencia canónica. No es evidencia de mercado real.

## Revisión visual: pendiente

Se abrió previamente la pantalla Laboratorio en navegador integrado y se obtuvo una toma de 1440×1000. La revisión de la imagen detectó composición incompleta en la barra lateral; **se excluye como captura aprobada**. No se presenta como vista completa correcta ni se retoca. Inventario explícito en evidencia.

En la reanudación, el inventario de navegadores fue vacío y `createBrowserTab(iab)` indicó Browser is not available: iab. El intento anterior de seleccionar Edge con mcp__cua_repl se detuvo porque no pudo determinar su URL con confianza suficiente para aplicar su política. No fue un rechazo por falta de autorización del usuario, ni se eludieron controles. La apertura en Codex quedó queued, no confirmada visible.

Pendientes: recorrido gráfico final calcular/guardar/reabrir, capturas escritorio 1440×1000 y móvil 390×844, teclado en el nuevo módulo, zoom nativo al 200 % y movimiento reducido activado. AppTest y reapertura por API no sustituyen estos pasos. Comparación real multiactivo, grandes volúmenes y seis integraciones heredadas también siguen pendientes.

## Evidencia histórica separada

- CB-RP-001: 276 aprobadas/6 omitidas, persistencia de expediente y lectura real tras reinicio.
- Biblioteca: 251/6; HBT-CEN-004: 238/6 con reutilización y arranque Windows→WSL.
- Entrega UI anterior, evidencia externa: Linux, CPython 3.11.17; pytest -q -ra 194 aprobadas/6 omitidas; ruff check . aprobado; arranque/revisión con datos de demostración. Corresponde a aquella entrega.

La validación global de CB-RP-002 queda **parcial**, con pruebas automáticas, lectura real y persistencia confirmadas, y cierre visual pendiente. El ZIP entrega código/MD completos, resultados reales y sintéticos separados, pruebas, inventario, patch de esta entrega y hashes. No incluye secretos ni cuaderno privado.
