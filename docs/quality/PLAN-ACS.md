# Plan de ACS · ReservaSalud · v0.1

<!--
Estructura de las diapositivas 3.8.3 (contenido mínimo de cada sección) y 3.8.4
(extracto del plan v3.2 de ReservaSalud) del Tema 3.
Este documento explica el QUÉ y el PORQUÉ. El CÓMO ejecutable vive en el repositorio:
.github/workflows/, .pre-commit-config.yaml, pyproject.toml, sonar-project.properties...
Cada cambio de este plan se hace por Pull Request, como el código.
-->

| Versión | Fecha | Autor | Cambios |
|---|---|---|---|
| 0.0 | — | — | Plantilla vacía |
| 0.1 | 2026-12-22 | asuarez68 (E011) | Primera versión: alcance, normativa, roles, DoD, pruebas, gates G0–G6, seguridad, línea base, riesgos y revisión (Lab 2) |
| 0.1 | 2026-12-25 | asuarez68 (E011) | Cierre del Lab 2: G0–G3 implantados, campos de G4–G6 completos y RC-4 precisado (sugerencias de la revisión del PR #20); columna v1.0.0 de §12 |

## 1. Propósito, alcance y contexto  ·  Lab 2
<!-- Producto, usuarios, características críticas ISO/IEC 25010 y requisitos de calidad medibles. -->
ReservaSalud es una plataforma SaaS de citas médicas para clínicas privadas en España, y `citas-api` es el servicio que se encarga de sus citas. Con esta API se puede reservar una cita (`POST /citas`), y entonces le asigna un profesional y avisa al paciente por SMS, y también cancelarla (`DELETE /citas/{id}`), ver el historial de un paciente por su teléfono y listar las especialidades.
La usan directamente otros programas, como la web o la app de la clínica, porque la API no tiene pantallas, pero quienes están detrás pidiendo y cancelando las citas son los pacientes.

**Línea base (Parte C, versión 0.9):** 431 líneas de código; mantenibilidad A en SonarQube Cloud, con 36 min de deuda técnica (ratio 0,3 %); 7 vulnerabilidades y 0 security hotspots; V(G) de `reservar` 13 y de `cancelar` 5; hotspot `servicio_citas.py` con 240 (10 cambios × 24) frente a 15 del siguiente; bus factor: Marta Ruiz hizo 8 de los 10 cambios (80 %); 4 de 15 commits con Conventional Commits; ninguna prueba automatizada. Detalle en §12.

### Requisitos de calidad medibles

| ID | Característica · subcaracterística | Requisito medible | Cómo se mide (evidencia) |
|---|---|---|---|
| RC-1 | Seguridad · Confidencialidad | 0 vulnerabilidades altas o críticas abiertas más allá del plazo de §8 | Semgrep y Trivy en G1, SonarQube Cloud en G2 |
| RC-2 | Mantenibilidad · Modularidad | 0 contratos de arquitectura rotos en `main` | import-linter en G0 y G1 |
| RC-3 | Mantenibilidad · Capacidad para ser probado | Pondría como límite 10 ms de media por prueba unitaria, con Docker apagado: ahora tardan 3,3 ms, así que hay margen, y una prueba que usara la base de datos o el servidor de SMS (unos 100 ms) se notaría enseguida. | Lo comprobaría con `scripts/medir_suites.sh`, que da la media por prueba (evidencia E10a), y lanzando la suite unitaria con Docker parado (evidencia E10b). |
| RC-4 | Fiabilidad · Disponibilidad | Como mínimo, 99 de cada 100 reservas tienen que salir bien. La respuesta puede tardar como máximo 2 segundos, en al menos 95 de cada 100 reservas. He elegido la fiabilidad porque, si la reserva falla, el paciente se queda sin cita, y eso es peor que esperar un segundo más. | Se medirá en el Lab 5 con los registros (logs) de `citas-api` en producción, donde cada `POST /citas` tiene que quedar apuntado con su código de respuesta y lo que tardó, para contar cuántas salieron bien y cuántas bajaron de 2 segundos. No cuento el 409 como fallo. Si los tres cardiólogos están ocupados a las 10:00, contestar «No hay profesionales libres» es la respuesta correcta. Si lo contara como fallo, un día con la agenda llena bajaría del 99 % aunque la API funcionara perfectamente. Cuento como fallo que el sistema se rompa y no pueda atender la petición, por ejemplo cuando se cae la base de datos y la API contesta 500. Lo mido por mes. Si lo midiera por día, un solo mal día ya incumpliría el 99 %. |

## 2. Marco normativo  ·  Lab 2
<!-- RGPD (datos de salud), CRA o NIS2 (y por qué), ENS si aplica, AI Act para la IA de huecos. -->
**RGPD (datos de salud).**
1. Pruebas: No, no se deben usar datos de pacientes reales; usaría datos inventados, con nombres y teléfonos ficticios que no sean de nadie.
2. Registros: No debería apuntar el teléfono, el nombre, la especialidad ni el texto del SMS, solo datos técnicos como la operación, el código de respuesta, lo que tardó y, si hace falta, un identificador interno de la cita.
3. IA: No se pueden pegar nunca datos de pacientes reales, ni sueltos ni dentro de logs, capturas o copias de la base de datos, y tampoco contraseñas o claves del sistema.

**CRA o NIS2.** Le afecta NIS2, porque ReservaSalud da un servicio online del que dependen clínicas privadas, así que tiene que gestionar sus riesgos y avisar de los incidentes. El CRA no le aplica directamente, porque no vende un producto con software, sino un servicio que se usa por internet.

**AI Act (IA de sugerencia de huecos).** Sí, estoy de acuerdo, porque esa IA solo sugiere huecos libres y no decide nada sobre la salud del paciente: ni diagnósticos, ni tratamientos, ni quién necesita ser atendido antes. Si se equivoca, lo peor que suele pasar es que proponga una hora mala o un hueco que ya está ocupado, y eso se arregla eligiendo otro.

## 3. Organización y roles  ·  Lab 2
<!-- Quién decide qué: RACI mínimo, CODEOWNERS, revisor asignado. -->
R = lo hace · A = aprueba / tiene la última palabra · C = se le consulta · I = se le informa · – = no participa

| Tarea | Autor (asuarez68) | Revisor asignado (Kilian, @Kneggon) | Profesor (Tech Lead) |
|---|---|---|---|
| Escribir código y pruebas | R/A | I | – |
| Revisar un PR | C | R/A | – |
| Aprobar la fusión a `main` | R | A | I |
| Cambiar el plan de ACS | R | C | A |
| Decidir una arquitectura (ADR) | R | C | A |

CODEOWNERS: `.github/CODEOWNERS` (@asuarez68 y @Kneggon).

## 4. Objetivos de calidad (SLI, SLO y presupuesto de error)  ·  Lab 5
<!-- Se completa en el Lab 5. -->

## 5. Estándares y Definition of Done  ·  Lab 2
<!-- Estilo, revisión, documentación y criterios de aceptación de un PR. -->
Doy por terminado un PR cuando se cumple todo esto:

1. Commits claros: cada mensaje sigue Conventional Commits, con el tipo delante y una descripción corta, por ejemplo `fix(citas): evita reservar dos veces el mismo hueco`.
2. Issue enlazado: el PR dice qué tarea resuelve, por ejemplo con `Closes #12`, y no mezcla cambios que no tienen que ver.
3. Gates en verde: G0, G1, G2 y G3 han pasado sobre el último commit, sin saltarme ni desactivar ninguno.
4. Caracterización en verde: esas pruebas siguen pasando, así que no he cambiado sin querer cómo funcionaba el programa; si el cambio es a propósito, lo explico en el PR.
5. Uso de la IA declarado: digo qué herramienta he usado y para qué, y confirmo que he revisado y entiendo el resultado y que no he pegado datos de pacientes ni claves.
6. Revisión cerrada: Kilian ha aprobado el PR y no quedan conversaciones sin resolver.

## 6. Estrategia de pruebas  ·  Lab 2 (inicio) y Lab 3
<!-- Pirámide, tipos de prueba, cobertura, mutación, datos y entornos. -->
Quiero un 70 % unitarias, un 20 % integración y un 10 % extremo a extremo. En lo que tarda una prueba de caracterización (100 ms) se ejecutan unas 30 unitarias (3,3 ms), que además no necesitan Docker y me dicen mejor dónde está el fallo; las de arriba las dejo para comprobar que lo principal, como reservar y cancelar, funciona con todo conectado.
Hoy estoy en un 42,5 % unitarias (34) y un 57,5 % de caracterización (46), así que es un objetivo al que llegar poco a poco. Las pruebas nuevas serán sobre todo unitarias, y solo quitaré una de caracterización cuando lo que comprueba ya esté cubierto más abajo.
Actualización tras el PR #23 (v1.0.0): 35 unitarias (43,2 %) y 46 de caracterización (56,8 %), como en el §12.

## 7. Quality Gates  ·  Lab 2 (G0–G3), Lab 3 (G5), Lab 4 (G4), Lab 5 (G6)
<!-- Para cada gate: criterio, umbral, acción (hard/soft), responsable y evidencia (diapositivas 3.4.2 y 3.4.3). -->
| Gate | Criterio | Umbral | Acción | Responsable | Evidencia | Estado |
|---|---|---|---|---|---|---|
| G0 | Antes de cada commit: Ruff, Gitleaks e import-linter (pre-commit) | 0 errores de Ruff, 0 secretos en Gitleaks y 0 reglas de arquitectura rotas en import-linter | Hard: no se crea el commit | Yo, como autor | E12a, E12b · `.pre-commit-config.yaml` (hooks de Ruff, Gitleaks e import-linter) | Implantado (Lab 2) |
| G1 | En cada PR: build y pytest, Semgrep (SAST) y Trivy (SCA) en GitHub Actions | El build termina bien, pasa el 100 % de pytest, 0 hallazgos en Semgrep y 0 CVE altas o críticas con arreglo disponible en Trivy | Hard: el PR se queda en rojo y no se fusiona | Yo, como autor | E13a, E13b, E14a · checks «G1 · Build, estilo, arquitectura y pruebas», «G1 · SAST (Semgrep)» y «G1 · SCA (Trivy)» de `.github/workflows/calidad.yml` | Implantado (Lab 2) |
| G2 | SonarQube Cloud, quality gate «Sonar way» del código nuevo | El código nuevo cumple «Sonar way»: cobertura del 80 % o más, duplicación del 3 % o menos, nota A en seguridad, fiabilidad y mantenibilidad, y todos los puntos sensibles de seguridad revisados | Hard: no se fusiona | Yo lo arreglo y Kilian lo vigila al revisar | E13b · check «G2 · SonarQube Cloud (Sonar way)» | Implantado (Lab 2) |
| G3 | Revisión: CODEOWNERS y ruleset «main protegida» | Al menos 1 aprobación de un Code Owner que no sea el autor | Hard: GitHub rechaza la fusión | Kilian revisa y yo corrijo lo que me pida | E14b, E14c · `.github/CODEOWNERS` y ruleset «main protegida» (1 aprobación de Code Owner y los 4 checks obligatorios) | Implantado (Lab 2) |
| G4 | Quiero saber de qué commit salió, que está firmado, que su digest es el mismo que se probó y que no tiene vulnerabilidades críticas ni secretos. | El digest coincide con lo que se probó y la firma es válida | Hard: si no coincide se bloquea, porque no estaría desplegando lo que probé | Yo lo arreglo si falla, y el Tech Lead autoriza la publicación. Publicar una versión afecta a todos, así que no debería aprobarla solo quien la ha escrito | El log del pipeline | Planificado |
| G5 | Pruebo lo que solo se ve con el sistema desplegado: configuración, permisos, integraciones reales, migraciones, carga y rollback. | Pasan todas las pruebas sobre el sistema desplegado, las migraciones se aplican sin errores y el rollback a la versión anterior funciona | Hard: si algo falla paro el despliegue | Yo lo arreglo y Kilian revisa el resultado | El log del pipeline y el informe de la prueba de carga | Planificado |
| G6 | La comparo con la versión estable actual, al mismo tiempo y con tráfico equivalente, mirando errores, latencia y una métrica de negocio. Si sale peor, hago rollback de inmediato y después investigo la causa. | Doy marcha atrás si, frente a la versión estable, el porcentaje de errores sube más de 1 punto o la latencia p95 sube más de un 20 % | Hard: rollback de inmediato | Kilian vigila la comparación y yo hago el rollback y corrijo el fallo | Los logs de producción, donde comparo los errores y la latencia de las dos versiones | Planificado |

## 8. Seguridad y cadena de suministro  ·  Lab 2 y Lab 4
<!-- SAST, SCA, secretos y plazos de corrección por severidad. -->
| Severidad | Plazo de corrección |
|---|---|
| Crítica | 48 horas |
| Alta | 7 días (igual que en la Parte C) |
| Media | 30 días |
| Baja | 90 días |

Uso los plazos del plan de ReservaSalud para crítica, alta y media. El plan no fija plazo para la baja, así que propongo 90 días: el riesgo es pequeño y se puede corregir en el mantenimiento trimestral, sin quitar tiempo a lo urgente.

Controles al terminar el Lab 2: Gitleaks (secretos, G0), Semgrep con la regla propia `sql-construida-con-cadenas` (SAST, G1), Trivy (SCA, G1), Dependabot (alertas y actualizaciones de seguridad) y SonarQube Cloud (G2).

## 9. Despliegue y gestión de cambios  ·  Lab 4

## 10. Observabilidad e incidentes  ·  Lab 5

## 11. Fiabilidad y resiliencia  ·  Lab 5

## 12. Métricas e informes  ·  Lab 2 (línea base) y Lab 5
| Medida | Línea base (0.9, Parte C) | v1.0.0 |
|---|---|---|
| Líneas de código (SonarQube Cloud) | 431 | 389 |
| Calificación de mantenibilidad | A | A |
| Deuda técnica / ratio | 36 min / 0,3 % | 0 min / 0,0 % |
| Vulnerabilidades / security hotspots | 7 / 0 | 0 / 0 |
| Duplicación | 0,0 % | 0,0 % |
| V(G) máxima (Ruff) | 13 (`reservar`) | 8 (`validar_solicitud`) |
| Hotspot máximo (cambios × V(G)) | 240 (`servicio_citas.py`) | 30 (`api/app.py`: 2 cambios × 15) |
| Bus factor del hotspot | 80 % (Marta Ruiz) | 100 % (asuarez68: código nuevo del Lab 2) |
| Commits con Conventional Commits | 4 de 15 | 14 de 16 en el Lab 2 (hasta el PR #23) |
| Pruebas automatizadas | 0 | 81 (46 de caracterización y 35 unitarias); cobertura 99,7 % |

## 13. Riesgos  ·  Lab 2
<!-- Riesgos de calidad identificados, probabilidad, impacto y mitigación. -->
| Riesgo | Probabilidad | Impacto | Mitigación |
|---|---|---|---|
| 1. (bus factor) Marta Ruiz hizo 8 de cada 10 cambios de `servicio_citas.py`. Si se va o está de baja, nadie más conoce bien ese módulo: los arreglos se retrasan y es más fácil introducir errores | Media | Alto | Otra persona hace los próximos cambios del módulo y Marta los revisa, se añade un segundo responsable en CODEOWNERS y se documentan las reglas de las citas. Objetivo: que Marta baje del 50 % de los cambios en tres meses. |
| 2. (inyección SQL) Vuelve a colarse una consulta construida con texto del usuario y alguien lee o modifica datos de pacientes | Media, porque ya ha pasado una vez | Alto | Consultas siempre parametrizadas, un análisis estático (SAST) que bloquee el PR, y una prueba que repita el ataque anterior para que no reaparezca. |
| 3. (citas solapadas por duración) La API solo compara la hora de inicio. Si hay una cita de cardiología de 10:00 a 10:45, acepta otra a las 10:15 con el mismo médico, y un paciente espera o se queda sin atender | Alta, porque ocurre siempre que se pide una hora intermedia, sin que nadie reserve a la vez, y el Issue sigue abierto | Medio | Comparar el intervalo completo (hay solape si la nueva empieza antes de que acabe la existente y acaba después de que esta empiece) y cambiar `test_solapa_solo_compara_el_inicio`, que hoy fija el comportamiento erróneo, para que exija rechazar la cita de las 10:15. |

## 14. Mejora continua y revisión  ·  Lab 2
<!-- Frecuencia de revisión, quién aprueba y dónde queda el historial. -->
1. El plan se revisa cada trimestre, y también antes si hay un incidente grave o cambia un gate o un plazo.
2. Los cambios los aprueba el Tech Lead (el profesor), revisando el PR antes de fusionarlo. Yo preparo el cambio y consulto a Kilian antes de pedir la aprobación.
3. El historial queda en Git, dentro del propio repositorio: cada cambio entra por un PR, que guarda qué cambió, quién lo propuso, quién lo aprobó y por qué.
