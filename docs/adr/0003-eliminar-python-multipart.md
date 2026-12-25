# ADR-0003: Eliminar python-multipart

- **Estado:** aceptada
- **Fecha:** 2026-12-22
- **Decisores:** autor (R) y Tech Lead (A)

## Contexto
Trivy (G1) encontró en python-multipart 0.0.17 cuatro vulnerabilidades altas: CVE-2024-53981, CVE-2026-24486, CVE-2026-42561 y CVE-2026-53539 (evidencia E13a). citas-api no la usa: al quitarla, pytest siguió en verde y los cuatro checks del PR pasaron (evidencia E13b).

## Opciones consideradas
1. Actualizarla a una versión corregida (0.0.30), como propondría Dependabot
2. Eliminarla
3. No hacer nada y aceptar el riesgo

## Decisión
Elegimos la opción 2. citas-api no la usa, así que quitarla elimina las cuatro vulnerabilidades sin perder nada: pytest siguió en verde y los 4 checks pasaron (E13b).

* No la actualicé porque seguiría manteniendo una dependencia que no uso. La 0.0.30 corrige estas cuatro CVE, pero cuando salga otra habría que volver a actualizarla.
* No la dejé como estaba porque son cuatro vulnerabilidades altas y mi plan (§8) da 7 días para corregirlas. No tiene sentido aceptar un riesgo a cambio de nada.

## Consecuencias
- Positivas: Hay una dependencia menos que vigilar y actualizar, y menos código ajeno que pueda atacarse.
- Negativas (lo que aceptamos pagar): Si alguien añade un formulario o una subida de archivos, FastAPI dará un error que pide python-multipart y habrá que volver a instalarla, en una versión corregida y no en la 0.0.17.
- Cómo sabremos si nos equivocamos (indicador y umbral): Si en los próximos seis meses hay que volver a añadirla porque una función la necesita, la eliminé demasiado pronto. El límite es 0 reincorporaciones; si ocurre, abriré una ADR nueva.
