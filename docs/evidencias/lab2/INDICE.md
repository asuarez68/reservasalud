# Índice de evidencias · Lab 2 · E011

| ID | Qué demuestra | Archivo | Commit | Enlace (PR, ejecución del pipeline o Release) |
|---|---|---|---|---|
| E1 | Versiones del equipo | [E1_20261220T162900Z.txt](E1_20261220T162900Z.txt) | `5b7d69a` | [PR #5](https://github.com/asuarez68/reservasalud/pull/5) |
| E2 | Push directo a main rechazado por el ruleset | [E2_20261220T162915Z.txt](E2_20261220T162915Z.txt) | `a133c5f` | [PR #5](https://github.com/asuarez68/reservasalud/pull/5) |
| E2b | Ruleset activo en el repositorio | [E2b_20261221T132055Z.txt](E2b_20261221T132055Z.txt) | `5000acc` | [PR #6](https://github.com/asuarez68/reservasalud/pull/6) |
| E3 | Reserva creada, historial y SMS en Mailpit | [E3_20261221T132101Z.txt](E3_20261221T132101Z.txt) | `5000acc` | [PR #6](https://github.com/asuarez68/reservasalud/pull/6) |
| E4 | Línea base de SonarQube Cloud en main | [E4_20261221T155544Z.txt](E4_20261221T155544Z.txt) | `004f53f` | [PR #7](https://github.com/asuarez68/reservasalud/pull/7) |
| E5 | Hotspots y bus factor del historial; V(G) con Ruff | [E5_20261221T160217Z.txt](E5_20261221T160217Z.txt) | `004f53f` | [PR #7](https://github.com/asuarez68/reservasalud/pull/7) |
| E7a | Prueba de inyección SQL en rojo antes de corregir | [E7a_20261221T161943Z.txt](E7a_20261221T161943Z.txt) | `ee053ca` | [PR #10](https://github.com/asuarez68/reservasalud/pull/10) |
| E7b | Prueba de inyección SQL en verde tras la consulta parametrizada | [E7b_20261221T161945Z.txt](E7b_20261221T161945Z.txt) | `ee053ca` | [PR #10](https://github.com/asuarez68/reservasalud/pull/10) |
| E8 | Revisión de servicio_citas.py hecha con IA (chat), copiada sin retocar | [E8_revision-ia.md](E8_revision-ia.md) | — | Revisión en un chat, no en el PR · subida en el [PR #18](https://github.com/asuarez68/reservasalud/pull/18) |
| E6 | Suite de caracterización completa en verde | [E6_20261221T161946Z.txt](E6_20261221T161946Z.txt) | `ee053ca` | [PR #10](https://github.com/asuarez68/reservasalud/pull/10) |
| E9 | Refactorización por pasos y caracterización en verde sin el servicio heredado | [E9_20261221T162131Z.txt](E9_20261221T162131Z.txt) | `dbc16eb` | [PR #11](https://github.com/asuarez68/reservasalud/pull/11) |
| E10a | Medición: cinco ejecuciones de cada suite | [E10a_20261221T162204Z.txt](E10a_20261221T162204Z.txt) | `0e7842e` | [PR #12](https://github.com/asuarez68/reservasalud/pull/12) |
| E10b | Pruebas unitarias en verde con Docker parado | [E10b_20261221T162240Z.txt](E10b_20261221T162240Z.txt) | `0e7842e` | [PR #12](https://github.com/asuarez68/reservasalud/pull/12) |
| E11a | Prueba de fuego: dos contratos rotos | [E11a_20261221T162310Z.txt](E11a_20261221T162310Z.txt) | `f3fac1e` | [PR #13](https://github.com/asuarez68/reservasalud/pull/13) |
| E11b | Tres contratos de arquitectura cumplidos | [E11b_20261221T162310Z.txt](E11b_20261221T162310Z.txt) | `f3fac1e` | [PR #13](https://github.com/asuarez68/reservasalud/pull/13) |
| E13a | G1 en rojo: Trivy bloquea la CVE de python-multipart | [E13a_20261222T174720Z.txt](E13a_20261222T174720Z.txt) | `d46ca8f` | [PR #14](https://github.com/asuarez68/reservasalud/pull/14) · [ejecución con Trivy en rojo](https://github.com/asuarez68/reservasalud/actions/runs/51127008829) |
| E13b | G1 y G2 en verde: cuatro checks superados | [E13b_20261222T175012Z.txt](E13b_20261222T175012Z.txt) | `035ce5f` | [PR #14](https://github.com/asuarez68/reservasalud/pull/14) |
| E12a | G0: Gitleaks bloquea un secreto | [E12a_20261222T175420Z.txt](E12a_20261222T175420Z.txt) | `fae97f8` | [PR #17](https://github.com/asuarez68/reservasalud/pull/17) |
| E12b | G0: import-linter bloquea un import prohibido | [E12b_20261222T175506Z.txt](E12b_20261222T175506Z.txt) | `fae97f8` | [PR #17](https://github.com/asuarez68/reservasalud/pull/17) |
| E14a | G1: Semgrep bloquea SQL construido con cadenas | [E14a_20261222T175749Z.txt](E14a_20261222T175749Z.txt) | `fae97f8` | [PR #15](https://github.com/asuarez68/reservasalud/pull/15) (prueba, cerrado sin fusionar) · [ejecución de Semgrep](https://github.com/asuarez68/reservasalud/actions/runs/51129461806) · subida en el [PR #17](https://github.com/asuarez68/reservasalud/pull/17) |
| E14b | G3: la fusión sin aprobación se rechaza | [E14b_20261222T175841Z.txt](E14b_20261222T175841Z.txt) | `fae97f8` | [PR #16](https://github.com/asuarez68/reservasalud/pull/16) (prueba, cerrado sin fusionar) · subida en el [PR #17](https://github.com/asuarez68/reservasalud/pull/17) |
| E14c | G3: estado del PR sin aprobación | [E14c_20261222T175844Z.txt](E14c_20261222T175844Z.txt) | `fae97f8` | [PR #16](https://github.com/asuarez68/reservasalud/pull/16) (prueba, cerrado sin fusionar) · subida en el [PR #17](https://github.com/asuarez68/reservasalud/pull/17) |
| E15 | Release v1.0.0 con notas y paquete de evidencias | [E15_20261227T181802Z.txt](E15_20261227T181802Z.txt) | `f50322a` | [Release v1.0.0](https://github.com/asuarez68/reservasalud/releases/tag/v1.0.0) |
