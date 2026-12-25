# ADR-0001: Refactorizar citas-api a puertos y adaptadores

- **Estado:** aceptada
- **Fecha:** 2026-12-22
- **Decisores:** autor (R) y Tech Lead (A)

## Contexto
Casi todo el riesgo estaba en un solo archivo: `servicio_citas.py` es el hotspot del proyecto, con 240 puntos frente a 15 del siguiente, y contiene `reservar`, con complejidad 13. Además, no había pruebas automáticas y `reservar` no se podía probar sin Docker, porque el servicio crea él mismo la base de datos, el SMS y el reloj, así que cualquier cambio podía romper algo sin que nadie lo notara. Para colmo, el 80 % de los cambios los había hecho Marta, de modo que, si ella faltaba, nadie más podía tocar ese código con seguridad.

Mediciones: Parte C de `docs/lab2-bitacora.md` (evidencias E4 y E5).

## Opciones consideradas
1. Puertos y adaptadores (arquitectura hexagonal)
2. Capas clásicas sin inversión de dependencias
3. No refactorizar y probar solo de extremo a extremo

## Decisión
Elegí puertos y adaptadores porque es la única de las tres que permite probar `reservar` sin Docker: el servicio recibe la base de datos, el SMS y el reloj desde fuera, y en las pruebas se le pasan dobles.

* Descarté las capas clásicas porque ordenan el código, pero la lógica seguiría creando ella misma la base de datos y el SMS. `reservar` seguiría sin poder probarse sin Docker, que era justo el problema.
* Descarté probar solo de extremo a extremo porque cada prueba tarda unos 100 ms frente a 3,3 ms, unas 30 veces más, y sigue necesitando Docker. Además, el diseño no mejora y, cuando una prueba falla, cuesta más saber dónde está el error.

## Consecuencias
- Positivas: Puedo probar `reservar` sin Docker, en unos 3,3 ms por prueba, y simular en las pruebas la hora que quiera o un fallo del SMS. Además, si cambio de proveedor de SMS o de base de datos, toco su adaptador y no las reglas de las citas.
- Negativas (lo que aceptamos pagar): Hay más código, más carpetas y más interfaces, y a alguien nuevo le costará más seguir una reserva de principio a fin. Además, los dobles pueden no comportarse como la base de datos real, así que sigo necesitando algunas pruebas con Docker.
- Cómo sabremos si nos equivocamos (indicador y umbral): Lo revisaré a los seis meses con dos indicadores:
  * Hotspot: ningún archivo debe superar 120 (cambios × V(G)), la mitad de los 240 que tenía `servicio_citas.py`. Si uno lo supera, por ejemplo `aplicacion/citas.py`, el problema solo se ha movido de sitio.
  * Excepciones de import-linter: no debe haber más de 3 `ignore_imports`. Si hay más, el equipo está esquivando la arquitectura porque no encaja con el proyecto.

  Si falla cualquiera de los dos, abriré una ADR nueva para revisar esta decisión.
