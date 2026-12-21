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

## Sesión 2 (Partes D a F)

## Sesión 3 (Partes G y H)

## Sesión 4 (Partes I y J)
