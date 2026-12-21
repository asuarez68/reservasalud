"""Caracterización del horario de consulta: valores límite (BVA) y clases de equivalencia (EP)."""

from datetime import datetime, timedelta

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


def reservar(cliente, inicio: datetime):
    return cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))


@pytest.mark.parametrize(("hora", "minuto"), [(8, 0), (8, 15), (19, 15), (19, 30)])
def test_horas_dentro_del_horario(cliente, hora, minuto):
    assert reservar(cliente, dia_laborable(hora=hora, minuto=minuto)).status_code == 201


@pytest.mark.parametrize(("hora", "minuto"), [(0, 0), (7, 45), (19, 45), (23, 45)])
def test_horas_fuera_del_horario(cliente, hora, minuto):
    r = reservar(cliente, dia_laborable(hora=hora, minuto=minuto))

    assert r.status_code == 422
    assert r.json() == {"detail": "Fuera del horario de consulta"}


@pytest.mark.parametrize(("minuto", "segundo"), [(1, 0), (14, 0), (16, 0), (59, 0), (0, 1)])
def test_inicio_que_no_cae_en_un_cuarto_de_hora(cliente, minuto, segundo):
    r = reservar(cliente, dia_laborable(minuto=minuto).replace(second=segundo))

    assert r.status_code == 422
    assert r.json() == {"detail": "Las citas empiezan cada 15 minutos"}


@pytest.mark.parametrize(
    ("dia_semana", "codigo"),
    [
        pytest.param(0, 201, id="lunes"),
        pytest.param(4, 201, id="viernes"),
        pytest.param(5, 422, id="sabado"),
        pytest.param(6, 422, id="domingo"),
    ],
)
def test_solo_se_atiende_de_lunes_a_viernes(cliente, dia_semana, codigo):
    base = dia_laborable()
    inicio = base + timedelta(days=(dia_semana - base.weekday()) % 7)

    r = reservar(cliente, inicio)

    assert r.status_code == codigo
    if codigo == 422:
        assert r.json() == {"detail": "La consulta no abre en fin de semana"}
