# Revisión estructural de `servicio_citas.py` · Lab 2 · Parte F

Archivo revisado: `src/citas_api/servicio_citas.py` en la versión heredada (etiqueta `lab2-inicio`). Revisión según SOLID y los code smells del Tema 2, escrita con Conventional Comments.

## F.1 · Mi revisión (SOLID y code smells)

| Smell o principio | Dónde (línea) | Severidad | Comentario con Conventional Comments |
|---|---|---|---|
| DIP | `__init__` (línea 35), `reservar` (80 y 131) y `cancelar` (153, 155 y 172) | Alta | issue (blocking): la propia clase crea la base de datos y el cliente SMTP, y lee la hora con `datetime.now()`. Por eso no se puede probar `reservar` sin Docker. Propongo recibir las tres cosas por el constructor, a través de interfaces. |
| OCP y DRY | `DURACIONES` (línea 15) y el `if` de `reservar` (88-91) | Media | suggestion (non-blocking): la duración está en dos sitios. Si añadimos una especialidad de 60 minutos solo en `DURACIONES`, se aceptará, pero la cita durará 30 y no saldrá ningún error. Propongo calcular el fin con `DURACIONES[esp]` y borrar el `if`. |
| Separación de capas (SRP) | `import` de la línea 12, `reservar` (70-111) y `cancelar` (150-156) | Media | issue (non-blocking): la lógica de negocio lanza `HTTPException`, así que las reglas de las citas dependen de FastAPI y de códigos como 409 o 422. Propongo lanzar excepciones propias, como `CitaNoExiste`, y traducirlas a HTTP en `api/`. |

## F.3 · Auditoría de la revisión con IA (evidencia E8)

La revisión completa, tal cual la dio la IA, está en `docs/evidencias/lab2/E8_revision-ia.md`. Las líneas citadas son las de la versión `lab2-inicio`.

| Nº | Comentario de la IA (resumido) | Clasificación | Prueba que lo demuestra |
|---|---|---|---|
| 1 | L182: inyección SQL en `historial` (f-string con el teléfono) | Correcto | El commit `2bead12` («consulta parametrizada en el historial de pacientes») corrige justo ese fallo, y `tests/caracterizacion/test_seguridad.py` lo comprueba. |
| 5 | L35 y 131: DIP, crea ella misma la base de datos y el SMTP | Correcto | L35 llama a `create_engine(url)` y L131 a `smtplib.SMTP(...)`, dentro de la propia clase. |
| 6 | L80, 153, 155: `datetime.now()` hace no deterministas las pruebas | Correcto | L80, L153 y L155 usan `datetime.now()`: el resultado depende del momento en que se ejecute la prueba. |
| 8 | L15 y 88-91: dos fuentes de verdad para la duración | Correcto | L15 define `DURACIONES`, pero L88-91 vuelven a fijar 45 y 30 minutos con un `if`. |
| 9 | L99-109: el solapamiento solo compara la hora de inicio | Correcto | L103 busca `inicio = :i` y no mira `fin`. Lo demuestra `test_solapa_solo_compara_el_inicio`. |
| 11 | Si el SMS falla, la cita ya está guardada pero devuelve 500 | Correcto | La transacción (L93-119) se confirma antes de enviar el SMS (L131-133). Ningún `try` recoge el fallo, así que la API devuelve 500 con la cita ya guardada. |
| 14 | Condición de carrera al reservar | Correcto | Entre comprobar el hueco (L100-106) y guardar (L112-119) no hay bloqueo, y la tabla (L51-56) no tiene ninguna restricción que impida duplicados. |
| 3 | L131: SMTP sin cifrar ni autenticar | Discutible | Es verdad que L131 no cifra ni autentica, pero el servidor por defecto es `localhost` (L36). Es grave si la pasarela está en internet, y mucho menos si está en la red interna. |
| 12 | Consultas N+1 en `reservar` e `historial` | Discutible | Hay una consulta por vuelta (L99-106 y L187-191), pero cada especialidad tiene 3 profesionales como mucho (L17-26). En `reservar` apenas se nota; en `historial` crece con las citas del paciente. |
| 17 | Textos montados con `+` en vez de f-strings | Discutible | L127-129 usan `+`, pero funciona igual. Un f-string se lee mejor, pero es cuestión de estilo. |

## ✎ Comparación de las dos revisiones

1. Qué encontré yo que la IA no vio: Nada: mis tres problemas también están en su lista. El DIP es su comentario 5, la duración repetida es el 8 y la `HTTPException` en la lógica de negocio es el 7.
2. Qué vio la IA que yo no: Los otros 16. Los más importantes son fallos de comportamiento, no de diseño: la inyección SQL (1), la cita que queda guardada aunque falle el SMS (11) y la condición de carrera (14). Yo me fijé en los principios de diseño y ella también en qué pasa cuando algo falla.
3. Inyección SQL: Sí, es su comentario 1: señaló la línea 182 y la causa, un f-string con el teléfono dentro de la consulta.
4. Comprobarlo sin pruebas: Tendría que haber levantado la API con Docker y probado cada caso a mano. Para el 9, reservar a las 10:00 y a las 10:15 con todos los cardiólogos ocupados; para el 1, enviar un teléfono con código SQL y mirar la respuesta. Calculo unos minutos por comentario y horas en total, y habría que repetirlo tras cada cambio. Con las pruebas tardo segundos.
