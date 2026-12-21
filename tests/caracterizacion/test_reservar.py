"""Caracterización de POST /citas: fija lo que la API hace hoy, incluidos sus defectos."""

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


@pytest.mark.parametrize(
    ("especialidad", "fin_esperado"),
    [("cardiologia", "10:45:00"), ("dermatologia", "10:30:00"), ("medicina_general", "10:30:00")],
)
def test_la_duracion_depende_de_la_especialidad(cliente, especialidad, fin_esperado):
    r = cliente.post("/citas", json=solicitud(especialidad=especialidad))

    assert r.status_code == 201
    assert r.json()["fin"].endswith(fin_esperado)


@pytest.mark.parametrize(
    ("cambios", "detalle"),
    [
        ({"especialidad": "podologia"}, "Especialidad desconocida"),
        ({"paciente": ""}, "Faltan datos del paciente"),
        ({"telefono": ""}, "Faltan datos del paciente"),
        ({"inicio": "mañana a las diez"}, "Fecha no válida"),
        ({"inicio": "2020-01-07T10:00:00"}, "No se puede reservar en el pasado"),
    ],
)
def test_datos_no_validos_se_rechazan_sin_enviar_sms(cliente, buzon_sms, cambios, detalle):
    r = cliente.post("/citas", json=solicitud(**cambios))

    assert r.status_code == 422
    assert r.json() == {"detail": detalle}
    assert buzon_sms.mensajes() == []


@pytest.mark.parametrize("telefono", ["60011122", "+60011122", "600-111-222", "60011122a"])
def test_telefono_no_valido(cliente, telefono):
    r = cliente.post("/citas", json=solicitud(telefono=telefono))

    assert r.status_code == 422
    assert r.json() == {"detail": "Teléfono no válido"}


@pytest.mark.parametrize("telefono", ["600111222", "+34600111222", "600 111 222"])
def test_telefono_valido(cliente, telefono):
    assert cliente.post("/citas", json=solicitud(telefono=telefono)).status_code == 201


def test_sin_profesionales_libres_responde_409(cliente):
    respuestas = [cliente.post("/citas", json=solicitud()) for _ in range(3)]

    assert [r.status_code for r in respuestas] == [201, 201, 409]
    assert respuestas[0].json()["profesional"] == "Dr. Pablo Santos"
    assert respuestas[1].json()["profesional"] == "Dra. Elena Vidal"
    assert respuestas[2].json() == {"detail": "No hay profesionales libres"}


def test_defecto_conocido_acepta_citas_solapadas_del_mismo_profesional(cliente):
    """Defecto: solo se compara la hora de inicio, así que 10:15 no choca con 10:00-10:45.

    La prueba fija el comportamiento actual. Cuando se corrija, debe cambiar a propósito.
    """
    primera = cliente.post(
        "/citas",
        json=solicitud(especialidad="cardiologia", inicio=dia_laborable(hora=10).isoformat()),
    ).json()
    segunda = cliente.post(
        "/citas",
        json=solicitud(
            especialidad="cardiologia", inicio=dia_laborable(hora=10, minuto=15).isoformat()
        ),
    ).json()

    assert segunda["profesional"] == primera["profesional"]
    assert segunda["inicio"] < primera["fin"]
