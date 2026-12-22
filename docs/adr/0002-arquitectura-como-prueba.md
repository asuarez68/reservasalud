# ADR-0002: La arquitectura como prueba (import-linter)

- **Estado:** aceptada
- **Fecha:** 2026-12-22
- **Decisores:** autor (R) y Tech Lead (A)

## Contexto
Una persona puede olvidarse de una regla, no conocerla o saltársela con prisas, y en una revisión es fácil que un `import` de más pase desapercibido. La máquina comprueba todas las reglas en cada cambio, igual para todos, y avisa al momento, cuando arreglarlo cuesta un minuto y no meses después. Lo vi en la prueba de fuego E12b: en cuanto el dominio importó SQLAlchemy, import-linter falló y el cambio no pudo entrar.

Contratos en `pyproject.toml` (`[tool.importlinter]`); evidencias E11a, E11b y E12b. Arquitectura decidida en la ADR-0001.

## Opciones consideradas
1. Contratos ejecutables con import-linter, en G0 (pre-commit) y G1 (pipeline)
2. Revisión manual de los `import` en cada PR
3. Una prueba propia escrita con el módulo `ast` de Python

## Decisión
Elegimos la opción 1, import-linter.

* Revisión manual: La descarté porque depende de que Kilian mire todos los `import` de todos los PR sin despistarse nunca. Además, a ojo solo se ven los archivos que cambian en el PR, no los imports indirectos. En la E12b el cambio estaba en `dominio/`, pero también rompió el contrato de los casos de uso, y nadie lo habría visto mirando `aplicacion/`, porque ahí no se tocó nada.
* Prueba propia con `ast`: La descarté porque sería un programa más que tendría que escribir, probar y mantener yo, y un error suyo podría dar por buena una violación. `ast` solo me da los imports de cada archivo: para detectar los indirectos, como el de la E12b, tendría que construir yo el grafo completo de dependencias, que es lo que import-linter ya hace y mantiene su comunidad.

## Consecuencias
- Positivas: ver Contexto.
- Negativas (lo que aceptamos pagar): Que el contrato salga en verde sin que la arquitectura se respete. Puede pasar porque alguien con prisa añada un `ignore_imports`, o porque una regla esté mal escrita y no cubra un módulo nuevo. Lo peligroso es la falsa seguridad: nadie mira lo que está en verde.
- Cómo sabremos si nos equivocamos (indicador y umbral): Cada excepción entra por un PR que aprueba el Tech Lead, y se justifica en una ADR que dice por qué hace falta y cuándo se quitará. El límite es el de la ADR-0001: como máximo 3 `ignore_imports`; con el cuarto se revisa la arquitectura. Para las reglas mal escritas, repito la prueba de fuego E12b cada vez que cambie un contrato o se añada un módulo: meto un `import` prohibido y compruebo que falla.
