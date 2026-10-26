# Centauro Bridge

Aplicación local para extraer datos de Massive, almacenarlos en MongoDB Atlas, comprobar su procedencia y explorarlos desde el dashboard.

## CB-RP-001 — Expedientes persistentes

Entrega del 25 de octubre de 2026, Bolivia. **Expedientes** permite crear investigaciones con nombre, objetivo y notas, asociar hasta cuatro datasets mediante una lectura canónica y recuperarlas al reiniciar. Cada expediente tiene su propia identidad y revisión; archivar o desvincular no borra datos de mercado.

Se conserva la Biblioteca anterior: Inicio, Mis datos, Nueva extracción, Actividad, Investigación y Conexiones. Investigación sigue siendo el comparador de snapshots de sesión. **El Laboratorio CB-RP-002 permanece pendiente.**

## Abrir en este PC

Use **Centauro Bridge** en el escritorio o `Iniciar-Centauro-Bridge.cmd`. El arranque Windows → Ubuntu-24.04/WSL utiliza la `.venv` Linux existente y abre http://127.0.0.1:8504/. No ejecute `uv sync` desde Windows sobre esa `.venv`.

En Conexiones active el perfil existente `mvp`, alias `atlas-mvp`, base `centauro_bridge_mvp`, plan `unknown`, con las credenciales privadas existentes. No se guardan en disco por la UI; después de reiniciar debe reactivar el perfil para leer Atlas. Los expedientes y sus notas pueden consultarse sin credenciales.

El estado permanece en `%LOCALAPPDATA%\CentauroBridge`. No lo sustituya con el ZIP de código. `research.sqlite3` aloja el cuaderno y los expedientes, separado de `jobs.sqlite3`. Se inicializa al guardar la primera nota o expediente; la migración de Expedientes es aditiva y conserva `annotations`.

## Recorrido breve

1. Expedientes → Crear expediente: escriba nombre y objetivo, añada notas si desea y guarde.
2. Mis datos → elija un conjunto → Añadir a expediente → seleccione el expediente → Verificar y vincular al expediente.
3. En Expedientes, guarde las ediciones. Abrir y verificar datos consulta otra vez el lector canónico; la referencia guardada no certifica integridad actual.
4. Reinicie desde el lanzador: nombre, objetivo, notas y asociaciones siguen guardados. Active el perfil original para volver a verificar.

## Resultado comprobado

**276 pruebas aprobadas y 6 omitidas**, suite completa en WSL/CPython 3.11.16. Ruff y formato sobre los ocho Python cambiados: aprobados. Ruff global conserva tres avisos heredados del diagnóstico TLS; formato global conserva 31 archivos pendientes. `git diff --check` aprobado.

Se creó `CB-RP-001 · AAPL` desde la app, se vinculó el conjunto real AAPL/2026-10-23, se guardó una nota y se reinició desde Windows. El expediente, revisión 3 y referencia son idénticos antes/después. La lectura autenticada posterior volvió a mostrar una barra y una página verificadas. Los dos jobs anteriores permanecen iguales; esta entrega no creó extracciones ni llamó a Massive.

## Documentación

- [Guía completa](docs/user-guide.md), [inicio rápido](docs/quickstart.md) y [Demo Day](docs/demo-day.md).
- [Expedientes: API, migración y límites](docs/expedientes.md).
- [Validación y evidencia](docs/validation.md), [arquitectura](docs/architecture.md) y [registro de desarrollo](docs/development-log.md).
- Las ediciones previas completas se conservan en `docs/history/pre-cb-rp-001-*`; sus resultados no se atribuyen a esta ejecución.

## Alcance y entrega

Catálogo local por destino/extracción; no es un administrador general de Atlas. No hay trading, IA, broker, cola, planificador ni multiusuario. Sin cambios en Pegazu, motor, perfiles, reglas Atlas o credenciales. Sin commit ni push.

El ZIP contiene código completo, MD completos, pruebas y evidencia pública. Excluye credenciales, SQLite privados, `.git`, `.venv` y cachés. La exportación JSON del expediente es técnica: omite también nombre, objetivo y notas libres. Zoom nativo al 200 %, movimiento reducido activado y carga masiva permanecen pendientes.
