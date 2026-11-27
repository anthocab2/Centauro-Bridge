# Inicio rápido — Centauro Bridge

> **Historical local setup:** these notes refer to the owner's installation,
> credentials, and saved state; they are not onboarding for a clean clone.
> The CB-RP-001 paragraph records the Laboratory as pending at that milestone;
> the later CB-RP-002 section supersedes that status. For the public synthetic
> example and current verification limits, see the [demo review](portfolio-demo-proposal.md).

1. Abra el acceso **Centauro Bridge** del escritorio. Dirección: `http://127.0.0.1:8504/`.
2. En **Conexiones**, active privadamente el perfil `mvp / atlas-mvp / centauro_bridge_mvp`, con las credenciales existentes. El plan declarado es `unknown`.
3. Entre en **Mis datos**. Los dos trabajos existentes aparecen como un conjunto AAPL del 23/10/2026.
4. Pulse **Verificar y abrir datos**. Se comprueban sus páginas actuales en Atlas. La prueba real devuelve una barra y cero duplicados exactos.
5. Cambie entre **Gráfico**, **Registros exactos** y **Procedencia**. Puede exportar CSV/JSON y consultar el documento canónico desde la app.
6. Para una solicitud nueva, use **Nueva extracción → Revisar solicitud → Iniciar extracción**. Revisar no envía. Si sólo desea ver lo existente, vuelva a Mis datos.
7. Consulte estados y reanudaciones en **Actividad**. Guarde notas/favoritos en el conjunto y consúltelos en **Investigación**.

La comparación necesita al menos dos conjuntos distintos abiertos y compatibles. Actualmente sólo hay uno real; una reutilización no crea otro conjunto.

Conserve el estado privado en `%LOCALAPPDATA%\CentauroBridge`. El ZIP no incluye credenciales, `.venv`, `jobs.sqlite3` ni `research.sqlite3`. La `.venv` existente es de WSL; no la sustituya desde Windows.

Consulte [guía completa](user-guide.md), [validación](validation.md) y [arranque Windows/WSL](hbt-cen-004-launcher.md).


## Expedientes — CB-RP-001

Desde Expedientes, cree una investigación con nombre y objetivo y guarde. En Mis datos, abra Añadir a expediente, seleccione el caso y pulse Verificar y vincular al expediente. En el caso, guarde notas explícitamente y use Abrir y verificar datos para una lectura nueva. Después del reinicio conserve el mismo directorio de estado y reactive el perfil para Atlas; el expediente se puede consultar sin perfil. [Guía completa](user-guide.md) y [contrato](expedientes.md). El Laboratorio sigue pendiente.

## Laboratorio — CB-RP-002

El Laboratorio ya está implementado. Abra el expediente AAPL y consulte el análisis guardado; se marca histórico y puede abrirse sin conexión. Active el perfil original para Calcular y releer Atlas. AAPL tiene una barra: mostrar No calculable acredita el control de suficiencia, no un fallo de conexión.

Para explicar comparación y fórmulas, use **Ver demo de dos series sintéticas**, indicando expresamente que no son datos reales. Muestre base 100, N, retorno acumulado, volatilidad, drawdown, metodología y exportación. La demo no se guarda en expedientes reales. La comparación multiactivo real permanece pendiente. El resultado actual y las comprobaciones visuales pendientes están en [validación](validation.md).
