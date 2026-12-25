"""La capa HTTP con dobles: traducción de errores de dominio a códigos de estado."""

from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from citas_api.api.app import Dependencias, crear_app, dependencias_de_produccion
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria

AHORA = datetime(2026, 11, 23, 9, 0)  # lunes
SOLICITUD = {
    "paciente": "Paciente Uno",
    "telefono": "600111222",
    "especialidad": "dermatologia",
    "inicio": "2026-11-30T10:00:00",
}


@pytest.fixture
def espia():
    return NotificadorEspia()


@pytest.fixture
def cliente(espia):
    app = crear_app(Dependencias(RepositorioEnMemoria(), espia, RelojFijo(AHORA)))
    with TestClient(app) as c:
        yield c


def test_reservar_devuelve_201_con_la_cita(cliente, espia):
    r = cliente.post("/citas", json=SOLICITUD)

    assert r.status_code == 201
    assert r.json() == {
        "id": 1,
        "profesional": "Dr. Pablo Santos",
        "especialidad": "dermatologia",
        "inicio": "2026-11-30T10:00:00",
        "fin": "2026-11-30T10:30:00",
    }
    assert len(espia.enviados) == 1


def test_datos_no_validos_se_traducen_a_422(cliente):
    r = cliente.post("/citas", json={**SOLICITUD, "especialidad": "x"})

    assert r.status_code == 422
    assert r.json() == {"detail": "Especialidad desconocida"}


def test_cita_no_encontrada_se_traduce_a_404(cliente):
    r = cliente.delete("/citas/42")

    assert r.status_code == 404
    assert r.json() == {"detail": "La cita no existe"}


def test_sin_disponibilidad_se_traduce_a_409(cliente):
    for _ in range(2):
        cliente.post("/citas", json=SOLICITUD)

    r = cliente.post("/citas", json=SOLICITUD)

    assert r.status_code == 409


def test_cancelar_devuelve_204_y_historial_incluye_estado(cliente):
    cliente.post("/citas", json=SOLICITUD)

    assert cliente.delete("/citas/1").status_code == 204
    assert cliente.get("/pacientes/600 111 222/citas").json()[0]["estado"] == "cancelada"


def test_especialidades_y_salud(cliente):
    assert len(cliente.get("/especialidades").json()) == 3
    assert cliente.get("/salud").json() == {"estado": "ok"}


def test_sin_database_url_no_arranca(monkeypatch):
    # Sin credenciales por defecto en el código: si falta la variable, falla al arrancar.
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(RuntimeError, match="DATABASE_URL"):
        dependencias_de_produccion()
