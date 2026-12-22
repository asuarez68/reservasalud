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

## Sesión 3 (Partes G y H)

## Sesión 4 (Partes I y J)
Prueba de fuego de G3.
