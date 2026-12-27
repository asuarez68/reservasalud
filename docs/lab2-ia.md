He leído la política de uso de IA de la asignatura.

# Declaración de uso de IA · Lab 2 · E011

## Entrada 1

- **Herramienta:** Claude (Anthropic)
- **Prompt (literal, copiado tal cual):** «hazlo tu» (tras adjuntar el PDF del Lab 2 y el zip reservasalud-lab2)
- **Código recibido (el fragmento, o la ruta del archivo donde está):** Lab2-codigo-reservasalud.zip: tests/caracterizacion/test_reservar.py, test_horario.py, test_cancelar_historial.py, test_seguridad.py; parches/fix-inyeccion-historial.patch; src/citas_api/dominio/, aplicacion/, adaptadores/, api/, main.py; tests/unit/; bloque [tool.importlinter] de pyproject.toml; .semgrep/reservasalud.yml; requirements.in y requirements.txt sin python-multipart
- **Dónde lo usé (parte, archivo o pregunta):** Partes E, G, H e I
- **Propósito (para qué lo necesitaba):** pruebas de caracterización, corrección de la inyección SQL, refactorización a puertos y adaptadores, pruebas unitarias con dobles, contratos de import-linter y regla propia de Semgrep
- **Qué hace (con mis palabras; línea a línea si es corto):**
  1. Caracterización: la foto de antes de la obra. Es como cuando vas a reformar un piso y antes haces fotos de todo, también de la grieta de la pared. No estás diciendo que la grieta esté bien, solo que ya estaba. Y si luego algo no coincide con la foto, es que lo has cambiado tú. Aquí la grieta sería la cita de las 10:15, que se le da a la Dra. Ferrer aunque siga ocupada.
  2. Inyección SQL: el papelito. Yo me lo imagino como darle una nota a la recepcionista: «busca las citas del teléfono ___». Alguien escribe en el hueco «ninguno, o dame todas» y ella va y lo obedece, como si fuera parte de la orden. Con el parche, lo del hueco ya es solo un texto que buscar, así que busca un teléfono que se llame así y no encuentra nada.
  3. Puertos y adaptadores: el enchufe. Una lámpara no sabe de qué central le viene la luz, solo necesita un enchufe. El puerto es el enchufe y el adaptador lo que conectas. Antes era como si la lámpara llevara el cable soldado a la central.
  4. Dobles: el simulador de vuelo. Es practicar sin avión, y encima eligiendo el tiempo que hace. Con el reloj falso decides tú qué hora es, y así puedes probar justo las 24 horas.
  5. import-linter: el portero. Es un portero con una lista de quién no puede entrar en cada planta. Si `smtplib` intenta entrar en el dominio, no pasa, aunque venga escondido dentro de otro módulo.
  6. Semgrep: el corrector ortográfico. Lee lo que has escrito sin ejecutarlo y te subraya un error concreto, que aquí es SQL que no es un texto fijo. O sea, el mismo error del punto 2.
  7. `python-multipart`: la puerta que nadie usa. Es como tener una puerta trasera con la cerradura rota. O cambias la cerradura y la vigilas siempre, o la tapias, porque total, por ahí no entra nadie. Y Trivy fue el que avisó de la cerradura.
- **Evidencia de ejecución:** E6, E7a, E7b, E9, E10a, E10b, E11a, E11b, E13a, E13b, E14a

## Entrada 2

- **Herramienta:** Claude (Anthropic), con control del navegador Chrome
- **Prompt (literal, copiado tal cual):** «no me funciona el raton ahora mismo podrias ayudarme» y «ya»
- **Código recibido (el fragmento, o la ruta del archivo donde está):** no aplica (configuración en GitHub: ruleset «main protegida» y los interruptores Dependency graph, Dependabot alerts, Dependabot security updates y Grouped security updates)
- **Dónde lo usé (parte, archivo o pregunta):** Parte A, pasos A.5 y A.6
- **Propósito (para qué lo necesitaba):** configurar GitHub mientras no me funcionaba el ratón
- **Qué hace (con mis palabras; línea a línea si es corto):**
  Ruleset «main protegida»: sin ruleset, cualquiera del equipo podría abrir el libro ya publicado y cambiar una página, y si se equivoca, el error les llega a todos los lectores. Con ruleset, el camino es este:

  1. Haces una copia y escribes ahí tu cambio. Eso es la rama.
  2. Dices «quiero meter esto en el libro». Eso es el PR.
  3. Otra persona lo lee y da el visto bueno, que es la aprobación.
  4. Y solo entonces entra en el libro, que es la fusión.

  Mis dos evidencias son dos intentos de saltarme ese camino:

  * E2: quise escribir directamente en el libro, sin pasar por los pasos 1 y 2.
  * E14b: aquí sí hice el PR, pero quise fusionar sin el paso 3.

  Lo importante es que no depende de que la gente se acuerde de la norma: GitHub directamente no te deja.

  Dependabot: mi programa usa piezas hechas por otros, como `fastapi` o `sqlalchemy`. A veces alguien descubre que una versión de una pieza tiene un fallo de seguridad, y yo ni me enteraría, porque no he tocado nada. De eso se ocupa Dependabot:

  1. Dependency graph: apunta qué piezas uso y en qué versión.
  2. Alerts: compara esa lista con los fallos conocidos y me avisa, en plan «esta tiene un problema».
  3. Security updates: me prepara el arreglo en un PR que sube la pieza a una versión corregida.
  4. Grouped: si hay cinco arreglos, intenta juntarlos en un PR en vez de abrirme cinco.

  Es lo que vi con `python-multipart`: la 0.0.17 tenía fallos conocidos y ya había versiones corregidas. Ahí lo detectó Trivy al revisar mi PR. La diferencia es que Dependabot vigila el repositorio todo el rato, aunque nadie suba nada.

  Cómo se unen las dos cosas: Dependabot me propone el arreglo en un PR, y el ruleset hace que ese PR también necesite aprobación. O sea, que ni Dependabot se salta el camino.
- **Evidencia de ejecución:** E2 y E2b

## Entrada 3

- **Herramienta:** Claude (Anthropic), con control del navegador Chrome
- **Prompt (literal, copiado tal cual):** «hazlo tu», «hazlo» y «sigue ya»
- **Código recibido (el fragmento, o la ruta del archivo donde está):** no aplica (creación del proyecto asuarez68_reservasalud en SonarQube Cloud e invitación de mi revisor kneggon como colaborador)
- **Dónde lo usé (parte, archivo o pregunta):** Paso A.4 y Paso C.1
- **Propósito (para qué lo necesitaba):** dar de alta el proyecto en SonarQube Cloud e invitar al revisor
- **Qué hace (con mis palabras; línea a línea si es corto):**
  Escribo código nuevo y abro un PR, y antes de que entre tiene que pasar dos revisiones: una la hace una máquina y la otra una persona.

  Revisión 1, la máquina (SonarQube): yo me lo imagino como la ITV de un coche. Lo llevas, lo miran por todas partes y te dan un informe con lo que está mal. SonarQube hace eso con mi código: lo lee entero y me dice qué está mal o qué convendría arreglar.

  * Dar de alta el proyecto es llevar el coche a la ITV, porque sin eso no hay nadie que lo mire.
  * Los 36 minutos son lo que calcula que tardaría en arreglar lo que encontró, no lo que tardó en revisarlo.
  * El 0,3 % y la A quieren decir que eso es muy poco para el tamaño de mi programa. Vamos, que el coche está muy bien.
  * El gate G2 es el «apto» o «no apto». Si el código que acabo de añadir no cumple el mínimo, no pasa. Mira solo lo nuevo.

  Revisión 2, la persona (Kilian): la máquina no sabe si mi cambio tiene sentido, así que eso lo mira una persona. Y no puedo ser yo, porque sería como corregirme mi propio examen. Por eso está Kilian. Pero GitHub no acepta el visto bueno de cualquiera, tiene que ser alguien con permiso en mi repositorio. Invitarlo como colaborador es darle ese permiso. Y CODEOWNERS es una lista que dice «si se toca esto, avisa a esta persona». Así GitHub le pide la revisión solo, sin que tenga que escribirle yo.

  En resumen: la máquina comprueba que el código esté bien hecho, y Kilian que el cambio tenga sentido. Si falta cualquiera de los dos, no entra en `main`.
- **Evidencia de ejecución:** E4

## Entrada 4

- **Herramienta:** Claude (Anthropic)
- **Prompt (literal, copiado tal cual):** varias preguntas como tutor («como se hace», «que hago», «compruebalo»…) y el dictado «2 nombre o tel vacío 422»
- **Código recibido (el fragmento, o la ruta del archivo donde está):** no aplica (explicaciones de las órdenes, instalación de Docker en WSL y transcripción a la bitácora de una nota que dicté yo)
- **Dónde lo usé (parte, archivo o pregunta):** Partes A y B; docs/lab2-bitacora.md (Paso B.3 y sesiones 2 a 4); docs/quality/PLAN-ACS.md; docs/adr/0001, 0002 y 0003; docs/revision-estructural.md; «Qué hace» de esta declaración
- **Propósito (para qué lo necesitaba):** entender los pasos y escribir en la bitácora mientras no me funcionaban el ratón ni el teclado
- **Qué hace (con mis palabras; línea a línea si es corto):**
  1. Como tutor: me ayudabas a llegar a las respuestas.
  2. Al transcribir: me ayudaba con fallos de ortografía, expresiones y detalles que se me olvidaron o eran erróneos, explicándolos. Al fin y al cabo, yo soy el último en corregir los errores.
- **Evidencia de ejecución:** no aplica

## Entrada 5

- **Herramienta:** Claude (Anthropic)
- **Prompt (literal, copiado tal cual):** «Actúa como revisor senior de código Python. Revisa este archivo como si fuera un Pull Request. Para cada problema indica: línea, principio o regla que incumple, gravedad (alta, media, baja) y una propuesta concreta de cambio. Incluye diseño (SOLID), seguridad, pruebas y estilo.» (instrucción de la guía, Paso F.2)
- **Código recibido (el fragmento, o la ruta del archivo donde está):** no aplica: es una revisión en texto, copiada sin retocar en docs/evidencias/lab2/E8_revision-ia.md
- **Dónde lo usé (parte, archivo o pregunta):** Parte F, pasos F.2 y F.3
- **Propósito (para qué lo necesitaba):** obtener la revisión con IA que pide la guía para auditarla
- **Qué hace (con mis palabras; línea a línea si es corto):**
  No la usé como respuesta: la revisé y la clasifiqué con pruebas.
- **Evidencia de ejecución:** E8

## Entrada 6

- **Herramienta:** Claude (Anthropic), con control del navegador Chrome
- **Prompt (literal, copiado tal cual):** «hazlo tu con mi ordenador», «pues haz hasta donde puedas», «hazlo», «mira» y «ya»
- **Código recibido (el fragmento, o la ruta del archivo donde está):** las órdenes de los bloques I-1 a I-6 (archivo parte-I-ordenes.md): copiar .pre-commit-config.yaml, sonar-project.properties, .github/workflows/calidad.yml y .github/CODEOWNERS desde plantillas/, y lanzar las pruebas de fuego E12a, E12b, E14a, E14b y E14c. Además, en el navegador: desactivar Automatic Analysis en SonarQube Cloud y endurecer el ruleset «main protegida» (1 aprobación, Code Owners, descartar aprobaciones antiguas, aprobación del último push, conversaciones resueltas y los 4 checks obligatorios con la rama al día)
- **Dónde lo usé (parte, archivo o pregunta):** Parte I, pasos I.1 a I.5
- **Propósito (para qué lo necesitaba):** implantar los gates G0 a G3 y guardar sus evidencias
- **Qué hace (con mis palabras; línea a línea si es corto):**
  Mi código pasa por varias revisiones antes de llegar a `main`, que es la versión oficial del proyecto. Si una falla, mi cambio se detiene hasta que lo arregle.

  1. pre-commit (G0). Un commit es guardar un cambio en el historial del proyecto. Cuando escribo `git commit`, mi ordenador comprueba tres cosas antes de guardarlo: Ruff (¿mi código sigue las normas de estilo?), Gitleaks (¿he dejado contraseñas o tokens escritos en el código?) e import-linter (¿alguna parte de mi código importa otra que tiene prohibida?). Si algo falla, el commit no se crea: corrijo el error y lo intento de nuevo. En la E12a se bloqueó el token falso, y en la E12b, el import prohibido.
  2. `calidad.yml` (G1 y G2). Un PR es una petición para añadir mi cambio a `main`. Al abrirlo, GitHub ejecuta automáticamente cuatro herramientas: pytest (¿mi programa funciona como debe?), Semgrep (¿hay código peligroso en lo que he escrito?), Trivy (¿las librerías que uso tienen fallos de seguridad conocidos?) y SonarQube (¿qué calidad tiene mi código nuevo?). Si una sale en rojo, mi PR queda bloqueado. En la E13a, Trivy detectó un problema en `python-multipart`; en la E13b se quitó esa librería y los 4 checks salieron en verde.
  3. CODEOWNERS es un archivo que indica quién es responsable de cada parte del código: Kilian y yo. GitHub lo usa para saber a quién pedir la revisión.
  4. Pruebas de fuego. Si un control nunca ha detectado un error, no puedo estar seguro de que funciona. Por eso provocamos cuatro errores a propósito: un token falso, un import prohibido, una consulta SQL insegura hecha con f-string y un intento de fusionar sin aprobación. Cada control tenía que bloquear su error; si alguno no lo hubiera hecho, habría que arreglar ese control.
  5. La regla de `main` (G3). Fusionar es añadir mi cambio a `main`. Solo puedo hacerlo si se cumplen las dos condiciones: los 4 checks están en verde y Kilian ha aprobado mi PR. Si cambio el código después de su aprobación, esta deja de valer y Kilian tiene que revisarlo otra vez, porque aprobó una versión anterior.

  El orden completo: hago `git commit` y mi ordenador revisa el cambio; abro un PR y GitHub ejecuta los 4 checks; Kilian lo revisa y lo aprueba; mi cambio se fusiona en `main`.
- **Evidencia de ejecución:** E12a, E12b, E13a, E13b, E14a, E14b y E14c

## Entrada 7

- **Herramienta:** Claude (Anthropic), con control del navegador Chrome
- **Prompt (literal, copiado tal cual):** «haz todo lo que puedas sin kilian»
- **Código recibido (el fragmento, o la ruta del archivo donde está):** no aplica (borrador de advisory GHSA-fgp8-jqq5-jg6j en GitHub: creado en el Paso C.5 y, tras fusionar la corrección, actualizado con la versión corregida 1.0.0 y cerrado)
- **Dónde lo usé (parte, archivo o pregunta):** Paso C.5 y Paso E (cierre del advisory)
- **Propósito (para qué lo necesitaba):** registrar la inyección SQL como aviso de seguridad y cerrarlo cuando quedó corregida
- **Qué hace (con mis palabras; línea a línea si es corto):**
  El aviso de seguridad registra de forma privada la inyección SQL encontrada: en qué consiste, su gravedad (alta), la versión afectada (0.9) y la que la corrige (1.0.0). Crearlo permite documentar el fallo sin exponerlo mientras se corrige. Una vez fusionada la corrección en `main` (PR #10), que saldrá en la versión 1.0.0, se cierra sin publicar porque el proyecto no tiene usuarios externos a los que avisar, y se conserva como constancia interna para el equipo.
- **Evidencia de ejecución:** E6, E7a y E7b

## Entrada 8

- **Herramienta:** Claude (Anthropic), con control del navegador Chrome
- **Prompt (literal, copiado tal cual):** «controla mi ordenador y sigue», «que hago ahora» y «vale, que hago ahora»
- **Código recibido (el fragmento, o la ruta del archivo donde está):** src/citas_api/api/app.py (función `dependencias_de_produccion`: `DATABASE_URL` sin valor por defecto) y tests/unit/test_api.py (`test_sin_database_url_no_arranca`). Además, las mediciones de la columna v1.0.0 de docs/quality/PLAN-ACS.md §12 (Ruff, pytest y la API de SonarQube Cloud) y los enlaces de docs/evidencias/lab2/INDICE.md
- **Dónde lo usé (parte, archivo o pregunta):** Parte J (PR #23 y PR de cierre del plan)
- **Propósito (para qué lo necesitaba):** corregir la vulnerabilidad Blocker secrets:S6698 que dejaba en rojo el quality gate de main y cerrar el plan v0.1 para la versión 1.0.0
- **Qué hace (con mis palabras; línea a línea si es corto):**
  Antes, si faltaba la variable `DATABASE_URL`, mi programa tiraba de una dirección que venía escrita en el código que me dio la IA, con el usuario y la contraseña de PostgreSQL a la vista de cualquiera que entrara en el repo. SonarQube me lo marcó como Blocker, y con razón. Así que la he quitado: ahora, si falta la variable, el programa no arranca y me dice que tengo que definirla. Con la prueba nueva compruebo justo eso: quito `DATABASE_URL`, intento arrancar la app y miro que falle con ese error. Así, si algún día alguien (o yo mismo) vuelve a meter una dirección por defecto, la prueba salta y me entero antes de publicar.
- **Evidencia de ejecución:** checks del PR #23 (G1 y G2 en verde) y E15
