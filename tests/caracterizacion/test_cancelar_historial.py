"""Caracterización de DELETE /citas/{id} y GET /pacientes/{telefono}/citas."""

import os
from datetime import datetime, timedelta

import pytest
from sqlalchemy import create_engine, text

from tests.caracterizacion.conftest import dia_laborable, solicitud


def guardar_cita(inicio: datetime) -> int:
    """Inserta una cita con cualquier fecha: la API no deja reservar en el pasado ni de noche."""
    motor = create_engine(os.environ["DATABASE_URL"])
    with motor.begin() as conn:
        cita_id = conn.execute(
            text(
                "INSERT INTO citas (profesional_id, paciente, telefono, especialidad, inicio, fin)"
                " SELECT id, 'Paciente Prueba Uno', '600111222', especialidad, :i, :f"
                " FROM profesionales ORDER BY id LIMIT 1 RETURNING id"
            ),
            {"i": inicio, "f": inicio + timedelta(minutes=45)},
        ).scalar_one()
    motor.dispose()
    return cita_id


def test_cancelar_responde_204_y_envia_sms(cliente, buzon_sms):
    cita_id = cliente.post("/citas", json=solicitud()).json()["id"]
    buzon_sms.limpiar()

    r = cliente.delete(f"/citas/{cita_id}")

    assert r.status_code == 204
    sms = buzon_sms.mensajes()
    assert len(sms) == 1
    assert sms[0]["para"] == "34600111222@sms.reservasalud.test"
    assert sms[0]["asunto"] == "Cita cancelada"


def test_cancelar_libera_el_hueco(cliente):
    primera = cliente.post("/citas", json=solicitud()).json()
    cliente.delete(f"/citas/{primera['id']}")

    segunda = cliente.post("/citas", json=solicitud()).json()

    assert segunda["profesional"] == primera["profesional"]


def test_cancelar_una_cita_que_no_existe(cliente):
    r = cliente.delete("/citas/999")

    assert r.status_code == 404
    assert r.json() == {"detail": "La cita no existe"}


def test_cancelar_dos_veces(cliente):
    cita_id = cliente.post("/citas", json=solicitud()).json()["id"]
    cliente.delete(f"/citas/{cita_id}")

    r = cliente.delete(f"/citas/{cita_id}")

    assert r.status_code == 409
    assert r.json() == {"detail": "La cita ya estaba cancelada"}


@pytest.mark.parametrize(
    ("antelacion", "codigo", "detalle"),
    [
        pytest.param(timedelta(hours=-1), 409, "La cita ya ha pasado", id="pasada"),
        pytest.param(
            timedelta(hours=23, minutes=59),
            409,
            "Solo se puede cancelar con 24 horas de antelación",
            id="menos-de-24h",
        ),
        pytest.param(timedelta(hours=24, minutes=1), 204, None, id="mas-de-24h"),
    ],
)
def test_antelacion_para_cancelar(cliente, antelacion, codigo, detalle):
    cita_id = guardar_cita(datetime.now() + antelacion)

    r = cliente.delete(f"/citas/{cita_id}")

    assert r.status_code == codigo
    if detalle:
        assert r.json() == {"detail": detalle}


def test_historial_ordenado_por_fecha_e_incluye_canceladas(cliente):
    tarde = cliente.post("/citas", json=solicitud(inicio=dia_laborable(hora=12).isoformat())).json()
    pronto = cliente.post("/citas", json=solicitud(inicio=dia_laborable(hora=9).isoformat())).json()
    cliente.delete(f"/citas/{tarde['id']}")

    citas = cliente.get("/pacientes/+34 600 111 222/citas").json()

    assert [(c["id"], c["estado"]) for c in citas] == [
        (pronto["id"], "activa"),
        (tarde["id"], "cancelada"),
    ]


def test_historial_de_un_telefono_sin_citas(cliente):
    r = cliente.get("/pacientes/699999999/citas")

    assert r.status_code == 200
    assert r.json() == []


def test_historial_distingue_el_telefono_con_y_sin_prefijo(cliente):
    cliente.post("/citas", json=solicitud(telefono="+34600111222"))

    assert cliente.get("/pacientes/600111222/citas").json() == []
