Herramienta: Claude (Anthropic) · Fecha: 2026-12-21 · Revisión hecha en un chat (no en el PR) · Archivo revisado: src/citas_api/servicio_citas.py (versión 0.9, heredada)

Prompt (instrucción de la guía, Paso F.2):

> Actúa como revisor senior de código Python. Revisa este archivo como si fuera un Pull Request.
> Para cada problema indica: línea, principio o regla que incumple, gravedad (alta, media, baja)
> y una propuesta concreta de cambio. Incluye diseño (SOLID), seguridad, pruebas y estilo.

---

# Revisión de `servicio_citas.py`

## Seguridad

**1. Línea 182 · Inyección SQL (CWE-89, OWASP A03) · Gravedad: alta**
`historial` construye la consulta con una f-string: `f" WHERE telefono = '{tel}' ORDER BY inicio"`. El teléfono llega desde la URL (`/pacientes/{telefono}/citas`) y solo se le quitan los espacios, así que un valor como `x' OR '1'='1` devuelve las citas de todos los pacientes. Son datos de salud: categoría especial del RGPD.
Propuesta: usar un parámetro con nombre, igual que en el resto del archivo: `text("... WHERE telefono = :t ORDER BY inicio")` y `{"t": tel}`.

**2. Línea 33 · Credenciales en el código · Gravedad: media**
El valor por defecto de `DATABASE_URL` incluye usuario y contraseña (`reservasalud:reservasalud`). Si la variable de entorno falta en producción, la aplicación arranca en silencio con credenciales conocidas.
Propuesta: no dar valor por defecto en producción y fallar al arrancar si falta `DATABASE_URL`, o leerlo de un gestor de secretos.

**3. Línea 131 · Conexión SMTP sin cifrar ni autenticar · Gravedad: baja**
`smtplib.SMTP(...)` se conecta en claro y sin `login`. Con una pasarela real, el número de teléfono y el texto del SMS viajarían sin cifrar.
Propuesta: `starttls()` y credenciales configurables, o un cliente de la pasarela que use HTTPS.

## Diseño (SOLID y smells)

**4. Líneas 29 a 201 · SRP (responsabilidad única) · Gravedad: alta**
`ServicioCitas` crea el esquema, valida datos, decide qué profesional se asigna, persiste, envía SMS y devuelve errores HTTP. Tiene al menos cinco motivos distintos para cambiar.
Propuesta: separar un dominio (reglas de validación y asignación), unos casos de uso (`ReservarCita`, `CancelarCita`, `ConsultarHistorial`) y unos adaptadores (repositorio SQL, notificador SMTP).

**5. Líneas 35 y 131 · DIP (inversión de dependencias) · Gravedad: alta**
El servicio crea él mismo sus dependencias externas: `create_engine(url)` en el constructor y `smtplib.SMTP(...)` en cada operación. No se pueden sustituir por dobles en una prueba, así que cualquier prueba de `reservar` necesita PostgreSQL y un servidor SMTP reales.
Propuesta: definir interfaces (`RepositorioCitas`, `Notificador`) e inyectarlas por el constructor.

**6. Líneas 80, 153 y 155 · Dependencia oculta del reloj · Gravedad: alta**
`datetime.now()` se llama directamente. La regla de las 24 horas y la de «no reservar en el pasado» no se pueden probar de forma determinista: el resultado de una prueba depende de cuándo se ejecute.
Propuesta: inyectar un `Reloj` con un método `ahora()` y, en las pruebas, usar uno fijo.

**7. Líneas 70 a 111 y 150 a 157 · La lógica de negocio conoce HTTP · Gravedad: media**
Las reglas de negocio lanzan `fastapi.HTTPException` con códigos de estado. El servicio queda atado a FastAPI y no se puede reutilizar desde otra entrada (una cola, una tarea programada, un CLI).
Propuesta: lanzar excepciones de dominio (`DatosNoValidos`, `SinDisponibilidad`, `CitaNoEncontrada`…) y traducirlas a códigos HTTP en la capa de la API.

**8. Líneas 15 y 88 a 91 · Dos fuentes de verdad para la duración (DRY, OCP) · Gravedad: media**
`DURACIONES` dice que cardiología dura 45 minutos, pero el cálculo de `fin` no lo usa: repite la regla con un `if esp == "cardiologia"`. Si mañana se añade una especialidad de 60 minutos, `/especialidades` diría 60 y la cita se guardaría con 30.
Propuesta: `fin = inicio + timedelta(minutes=DURACIONES[esp])`.

**9. Líneas 99 a 109 · Solapamiento de citas mal comprobado · Gravedad: alta**
La disponibilidad solo compara la hora de **inicio** (`inicio = :i`). Una cita de cardiología a las 10:00 (hasta las 10:45) no impide asignar al mismo profesional otra a las 10:15.
Propuesta: comprobar el solapamiento de intervalos (`inicio < :fin AND fin > :inicio`). Antes de corregirlo, fijar con una prueba el comportamiento actual y abrir un Issue, porque cambia lo que ve el usuario.

**10. Líneas 121 a 133 y 163 a 174 · Código duplicado al enviar el SMS (DRY) · Gravedad: media**
La construcción del mensaje y el envío por SMTP están copiados en `reservar` y en `cancelar`.
Propuesta: un único método o adaptador `enviar(telefono, asunto, texto)`.

**11. Líneas 93 a 133 · El SMS se envía fuera de la transacción y sin tratar errores · Gravedad: media**
Si el servidor SMTP falla, la cita ya se ha guardado pero la API devuelve un error 500. El paciente cree que no tiene cita y puede reservar otra.
Propuesta: decidir explícitamente qué pasa si falla el aviso: reintentar, encolarlo o registrarlo y devolver igualmente la cita creada.

**12. Líneas 99 a 106 y 186 a 190 · Consultas N+1 · Gravedad: baja**
`reservar` hace una consulta por profesional y `historial` hace una consulta por cita para obtener el nombre del profesional.
Propuesta: un `JOIN` con `profesionales` en `historial` y una sola consulta de disponibilidad en `reservar`.

**13. Líneas 38 y 40 a 65 · Efectos secundarios en el constructor · Gravedad: media**
`__init__` crea tablas y carga datos de ejemplo. Instanciar la clase (lo que hace `main.py` al importarse) ya modifica la base de datos.
Propuesta: mover la creación del esquema a migraciones (por ejemplo, Alembic) o a un paso de arranque explícito.

**14. Líneas 93 a 119 · Condición de carrera al reservar · Gravedad: media**
Dos peticiones simultáneas pueden ver al mismo profesional libre y crear dos citas a la misma hora, porque la comprobación y la inserción no están protegidas.
Propuesta: una restricción única en la base de datos sobre `(profesional_id, inicio)` para las citas activas, o un bloqueo `SELECT ... FOR UPDATE`.

## Pruebas

**15. Todo el archivo · Sin pruebas automatizadas · Gravedad: alta**
No hay pruebas que fijen el comportamiento. Por el DIP (punto 5) y el reloj (punto 6), cualquier cambio es arriesgado.
Propuesta: primero, pruebas de caracterización de extremo a extremo contra la API; después, refactorizar e introducir pruebas unitarias con dobles.

## Estilo

**16. Líneas 67 y 143 · Falta de tipos · Gravedad: baja**
`reservar(self, datos)` recibe un `dict` sin tipar y `cancelar(self, cita_id)` no indica tipos. Los errores de nombre de campo solo se ven en tiempo de ejecución.
Propuesta: anotaciones de tipo o recibir directamente el modelo Pydantic.

**17. Líneas 126 a 130 y 167 a 171 · Concatenación de cadenas · Gravedad: baja**
Los textos se montan con `+` y `str(...)`.
Propuesta: f-strings, que son más legibles.

**18. Línea 79 · Excepción relanzada sin encadenar · Gravedad: baja**
`raise HTTPException(...)` dentro de `except ValueError:` sin `from`. Se pierde la causa original al depurar (regla B904 de Ruff).
Propuesta: `raise ... from exc`.

**19. Líneas 131 a 133 y 172 a 174 · Conexión SMTP sin `with` · Gravedad: baja**
Si `send_message` lanza una excepción, `s.quit()` no se ejecuta y la conexión queda abierta.
Propuesta: `with smtplib.SMTP(...) as s: s.send_message(msg)`.

## Resumen

Prioridad de corrección: la inyección SQL (1), con una prueba en rojo antes del arreglo; después, la red de pruebas de caracterización (15), y con ella la separación por responsabilidades e inyección de dependencias (4 a 7), que hacen posible probar las reglas del negocio sin infraestructura.
