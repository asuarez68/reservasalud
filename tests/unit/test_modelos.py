"""Pruebas unitarias de las reglas puras del dominio."""

from datetime import datetime, timedelta

import pytest

from citas_api.dominio.agenda import Franja, solapa
from citas_api.dominio.errores import DatosNoValidos
from citas_api.dominio.modelos import normalizar_telefono, validar_solicitud

AHORA = datetime(2026, 11, 23, 9, 0)  # lunes


def _validar(**cambios):
    datos = {
        "paciente": "Paciente",
        "telefono": "600111222",
        "especialidad": "dermatologia",
        "inicio_texto": "2026-11-30T10:00:00",
        "ahora": AHORA,
    }
    datos.update(cambios)
    return validar_solicitud(**datos)


@pytest.mark.parametrize(
    ("especialidad", "minutos"),
    [("cardiologia", 45), ("dermatologia", 30), ("medicina_general", 30)],
)
def test_la_duracion_sale_de_duraciones(especialidad, minutos):
    _, inicio, fin = _validar(especialidad=especialidad)

    assert fin - inicio == timedelta(minutes=minutos)


@pytest.mark.parametrize(
    ("cambios", "mensaje"),
    [
        ({"especialidad": "x"}, "Especialidad desconocida"),
        ({"telefono": ""}, "Faltan datos del paciente"),
        ({"telefono": "12345678"}, "Teléfono no válido"),
        ({"inicio_texto": "ayer"}, "Fecha no válida"),
        ({"inicio_texto": "2026-11-28T10:00:00"}, "fin de semana"),
        ({"inicio_texto": "2026-11-30T10:05:00"}, "cada 15 minutos"),
        ({"inicio_texto": "2026-11-30T07:45:00"}, "Fuera del horario"),
        ({"inicio_texto": "2026-11-30T19:45:00"}, "Fuera del horario"),
    ],
    ids=[
        "especialidad",
        "faltan_datos",
        "telefono_8_digitos",
        "fecha",
        "sabado",
        "minuto",
        "07:45",
        "19:45",
    ],
)
def test_reglas_de_validacion(cambios, mensaje):
    with pytest.raises(DatosNoValidos, match=mensaje):
        _validar(**cambios)


@pytest.mark.parametrize(
    ("telefono", "esperado"),
    [("+34 600 111 222", "+34600111222"), ("600111222", "600111222")],
)
def test_normalizar_telefono(telefono, esperado):
    assert normalizar_telefono(telefono) == esperado


def test_solapa_solo_compara_el_inicio():
    # Fija el comportamiento heredado que el Issue de citas solapadas describe.
    a = Franja(1, datetime(2026, 11, 30, 10, 0), datetime(2026, 11, 30, 10, 45))
    b = Franja(1, datetime(2026, 11, 30, 10, 15), datetime(2026, 11, 30, 10, 45))

    assert solapa(a, a) is True
    assert solapa(a, b) is False
