# Bitácora del Lab 2 · ReservaSalud

Una entrada por sesión: qué hice, qué medí, qué me bloqueó y cómo lo resolví.
Las cifras que pide la guía se copian aquí; el anexo de evidencias las referencia.

## Sesión 1 (Partes 0 a C)

### Versiones del equipo (A.7)

```text
Python 3.14.4
Docker version 29.1.3, build 29.1.3-0ubuntu4.1
Docker Compose version 2.40.3+ds1-0ubuntu1
```

### Reglas de negocio (B.3)

Al reservar (`reservar`):

1. Si el paciente pide cita de una especialidad que no es una de las tres de la clínica, la API devuelve el código 422 con el mensaje «Especialidad desconocida».
2. Nombre o tel vacío → 422 «Faltan datos del paciente».
3. Si el teléfono tiene letras, caracteres especiales, guiones o menos de 9 números → 422 «Teléfono no válido».
4. Si la fecha tiene palabras, frases o números que no forman una fecha → 422 «Fecha no válida».
5. Cuando la fecha es anterior a la de hoy (o a la hora actual) → 422 «No se puede reservar en el pasado».
6. Cuando se reserva un sábado o un domingo → 422 «La consulta no abre en fin de semana».
7. Cuando la cita empieza a una hora que no sea en punto, y cuarto, y media o menos cuarto → 422 «Las citas empiezan cada 15 minutos».
8. Cuando la cita está fuera del horario: antes de las 8:00 o después de las 19:30 → 422 «Fuera del horario de consulta».
9. Cuando no hay profesionales libres de esa especialidad a esa hora → 409 «No hay profesionales libres».

Al cancelar (`cancelar`):

10. Cuando la cita no existe → 404 «La cita no existe».
11. Cuando la cita ya estaba cancelada → 409 «La cita ya estaba cancelada».
12. Cuando la cita ya ha pasado → 409 «La cita ya ha pasado».
13. Cuando no se cancela con 24 h de antelación → 409 «Solo se puede cancelar con 24 horas de antelación».

### Mapa de componentes (B.4)

```text
navegador o curl → main.py → ServicioCitas → PostgreSQL         (rojo)
                                           → Mailpit (SMTP)     (rojo)
                                           → reloj del sistema  (rojo)
```

✎ Flechas rojas: 3.

✎ No se puede probar `reservar` sin Docker, porque si apagas la base de datos no se guarda la cita y si se apaga el SMS no envía el aviso y sale error.

### Parte C · Diagnóstico

#### C.1 · Línea base de SonarQube Cloud (rama main, evidencia E4)

| Medida | Valor |
|---|---|
| Líneas de código | 431 |
| Calificación de mantenibilidad | A |
| Deuda técnica | 36 min |
| Ratio de deuda técnica | 0,3 % |
| Vulnerabilidades / Security hotspots | 7 / 0 |
| Duplicación | 0,0 % |

✎ Qué me dice: Yo diría que solo en parte. SonarQube le da una A, pero esa nota no encaja del todo con lo que he medido: `reservar` tiene una complejidad de 13, el 80 % de los cambios los ha hecho una sola persona y además hay una inyección SQL. Por eso creo que la nota no refleja el miedo que puede tener el equipo a tocar este código.

#### C.2 · Complejidad ciclomática (Ruff, evidencia E5)

```text
servicio_citas.py:40   crear_tablas  V(G) = 3
servicio_citas.py:67   reservar      V(G) = 13
servicio_citas.py:143  cancelar      V(G) = 5
servicio_citas.py:176  historial     V(G) = 2
```

✎ V(G) de `cancelar`: 4 `if` → V(G) = 4 + 1 = 5. Sí coincide con Ruff.
✎ Ruff para `reservar`: 13.
✎ Umbral para el código nuevo: Elegiría un límite de 5, ya que obliga a escribir funciones muy pequeñas, fáciles de entender, de probar y de cambiar. El inconveniente es que hay que dividir mucho el código, por lo que es un límite más propio de equipos muy estrictos.

#### C.3 · Hotspots y bus factor (evidencia E5)

| Archivo | Cambios (commits) | Suma de V(G) de sus funciones | Cambios × V(G) |
|---|---|---|---|
| `src/citas_api/servicio_citas.py` | 10 | 1 + 3 + 13 + 5 + 2 = 24 | 240 |
| `src/citas_api/main.py` | 3 | 5 funciones × 1 = 5 | 15 |

✎ El hotspot es `servicio_citas.py` (240 frente a 15).
✎ Bus factor: Marta Ruiz hizo 8 de los 10 cambios de `servicio_citas.py`, el 80 %. Riesgo si se va: que no se sabe qué se puede hacer.
✎ Siguen Conventional Commits 4 de los 15 commits heredados.

#### C.4 · Ratio de deuda técnica

✎ Ratio = 36 min / (30 min/línea × 431 líneas) = 36 / 12 930 = 0,0028 = 0,28 % ≈ 0,3 %. Sí coincide con SonarQube → calificación A.

#### C.5 · Inyección SQL en el historial

✎ Severidad: alta, ya que causaría muchos problemas en el futuro. Plazo según el plan (alta): 7 días.
✎ SonarQube Cloud la detectó en C.1: regla pythonsecurity:S3649, «SQL Injection via HTTP request in ServicioCitas.historial()», gravedad Blocker, línea 179 de `servicio_citas.py`.

## Sesión 2 (Partes D a F)

### Parte D · Plan de ACS v0.1
Escrito en `docs/quality/PLAN-ACS.md` (§1, §2, §3, §5, §6, §7, §8, §12, §13 y §14) con RC-1 a RC-4. Decisión de arquitectura en `docs/adr/0001-arquitectura-hexagonal.md`. PR #20 (Issue #19).

### Parte E · Caracterización

#### E.3 · Partición de equivalencia de la hora de inicio
| Clase de equivalencia | ¿Válida o no válida? | Representante elegido |
|---|---|---|
| Antes de la apertura | No válida | lunes, 07:45 |
| Dentro del horario, en múltiplos de 15 minutos | Válida | lunes, 10:15 |
| Después del último inicio permitido | No válida | lunes, 19:45 |
| Minuto que no es múltiplo de 15 | No válida | lunes, 10:07 |
| Sábado o domingo | No válida | sábado, 10:00 |

#### E.3 · Valores límite
| Límite | Valor justo debajo | Valor en el límite | Valor justo encima |
|---|---|---|---|
| Apertura (08:00), con paso de 15 min | 07:45 → rechazada | 08:00 → aceptada | 08:15 → aceptada |
| Último inicio (19:30), con paso de 15 min | 19:15 → aceptada | 19:30 → aceptada | 19:45 → rechazada |

✎ Cardiología a las 19:30: Termina a las 20:15. La API la acepta, porque solo comprueba la hora de inicio (línea 86 del archivo antiguo) y las 19:30 están permitidas. No me parece bien si la consulta cierra a las 20:00: las citas de 30 minutos acaban justo a esa hora, pero la de cardiología se pasa 15 minutos. Propongo comprobar también la hora de fin, con lo que el último inicio de cardiología sería a las 19:15. Antes preguntaría a la clínica, porque la regla escrita solo habla del inicio y puede que lo acepten a propósito.

#### E.4 · La regla de las 24 horas
✎ Porque el servicio usa la hora real (`datetime.now()`), así que el resultado depende de cuándo se ejecute la prueba, no solo de si el código está bien. Puede fallar por dos motivos:

* No llega ni a reservar. Si la ejecuto un viernes o un sábado, mañana es fin de semana. Si la ejecuto a las 20:00, mañana a esa hora está fuera del horario. En ambos casos la API devuelve 422 y la prueba falla antes de comprobar la regla de las 24 horas.
* Reserva, pero cambia el resultado al cancelar. Si la cita es siempre mañana a las 10:00, a las 09:00 faltan 25 horas y la cancelación se acepta; a las 11:00 faltan 23 y se rechaza.

Con el reloj como puerto, la prueba fija la hora. Por ejemplo, "ahora es lunes a las 09:00", y el resultado es siempre el mismo.

Suite de caracterización en verde: evidencia E6. Inyección SQL en rojo y después en verde con la consulta parametrizada: E7a y E7b (PR #10).

### Parte F · Revisión estructural
Mi revisión, la auditoría de la revisión con IA (E8) y la comparación están en `docs/revision-estructural.md` (PR #18).


## Sesión 3 (Partes G y H)

### G.2 · Puertos
| Flecha roja (antes) | Puerto (ahora) | Adaptador real |
|---|---|---|
| Servicio → PostgreSQL, con `create_engine` (L35) | `RepositorioCitas` (`puertos.py`, L13) | `repositorio_sql.py` |
| Servicio → servidor SMTP, con `smtplib.SMTP` (L131 y L172) | `Notificador` (L22) | `notificador_smtp.py` |
| Servicio → reloj del sistema, con `datetime.now()` (L80, L153 y L155) | `Reloj` (L26) | `reloj_sistema.py` |

✎ Por qué el reloj es un puerto: Porque `datetime.now()` da una hora distinta cada vez y la prueba no la controla: la de las 24 horas pasaba o fallaba según el día y la hora en que se ejecutara. Con el puerto `Reloj`, en producción se usa la hora real y en las pruebas una fija, así que el resultado es siempre el mismo.

### G.8 · ¿Cuánto cuesta una suite que no es una pirámide?
Valores medidos (E10a): tc = 100,1 ms por prueba de caracterización (46 pruebas, media 4,605 s); tu = 3,3 ms por prueba unitaria (34 pruebas, media 0,114 s). N = 400, f = 0,9.

1. Todas de caracterización: 400 × 100,1 ms = 40 040 ms = 40,04 s
2. Con la pirámide: 0,9 × 400 × 3,3 + 0,1 × 400 × 100,1 = 1 188 + 4 004 = 5 192 ms ≈ 5,19 s
3. Cociente: 40 040 ÷ 5 192 ≈ 7,71
4. Comprobación: 100,1 ÷ 3,3 ≈ 30,33. Sí, 7,71 está entre 1 y 30,33.

Qué significa: Con la pirámide, la suite es unas 7,7 veces más rápida: pasa de 40 segundos a 5. No llega a 30 veces porque el 10 % de pruebas lentas se lleva 4 004 de los 5 192 ms, el 77 % del tiempo.

✎ Paso 6 · ¿Cumple el RC-3? Sí: mis pruebas unitarias tardan 3,3 ms de media, un tercio del máximo de 10 ms, y la E10b demuestra que pasan con Docker parado.

✎ Paso 6 · ¿Es determinista la prueba de las 24 horas? Lo he comprobado ejecutando la prueba con `faketime` como si fuera sábado a las 20:00, fuera del horario y en fin de semana: los tres casos (`23h59m`, `24h00m` y `24h01m`) siguen en verde. La prueba antigua habría fallado, porque "mañana" sería domingo y la API no dejaría ni reservar.

### H.2 · Dependencias transitivas (evidencias E11a, E11b y E12b)
✎ Porque `aplicacion/citas.py` importa `dominio/modelos.py`, y ese archivo ahora importa SQLAlchemy. La cadena es `aplicacion → dominio → sqlalchemy`: los casos de uso pasan a depender de SQLAlchemy aunque no lo ponga en ninguno de sus archivos. import-linter sigue la cadena entera, no solo los `import` directos, y por eso rompe también ese contrato.
Esto me dice que una dependencia se hereda: si A usa B y B usa C, A depende de C. Por eso el dominio es el sitio donde más cuidado hay que tener: todo lo demás depende de él, y un solo `import` ahí afecta a todas las capas.


## Sesión 4 (Partes I y J)

### Parte I · Gates G0 a G3
Pruebas de fuego: E12a (Gitleaks bloquea un secreto), E12b (import-linter bloquea un import prohibido), E13a (Trivy bloquea python-multipart), E13b (los cuatro checks en verde), E14a (Semgrep bloquea SQL construido con cadenas), E14b (la fusión sin aprobación se rechaza) y E14c (`BLOCKED` y `REVIEW_REQUIRED`). Decisión sobre python-multipart en `docs/adr/0003-eliminar-python-multipart.md`; contratos de arquitectura en `docs/adr/0002-arquitectura-como-prueba.md`.

### I.4 · Trivy y Dependabot
✎ 1. Ventaja de Trivy: Si alguien mete una dependencia vulnerable, Trivy pone el PR en rojo y lo bloquea en ese momento, antes de que llegue a `main`.
2. Ventaja de Dependabot: Si mañana sale una CVE nueva de una dependencia que ya está en `main`, se entera Dependabot, porque revisa el repositorio todos los días aunque nadie abra un PR: avisa al equipo con una alerta y, si hay versión corregida, abre él mismo el PR para actualizarla.
Trivy vigila la puerta y Dependabot vigila lo que ya está dentro, así que se complementan. Además, el PR que abre Dependabot también pasa por Trivy y por las pruebas antes de entrar.
