"""Pruebas unitarias de los casos de uso: sin base de datos, sin red, sin reloj real."""

from datetime import datetime, timedelta

import pytest

from citas_api.aplicacion.citas import CancelarCita, ConsultarHistorial, ReservarCita
from citas_api.dominio.errores import (
    CitaNoEncontrada,
    DatosNoValidos,
    OperacionNoPermitida,
    SinDisponibilidad,
)
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria

AHORA = datetime(2026, 11, 23, 9, 0)  # lunes
LUNES_10 = "2026-11-30T10:00:00"
INICIO_LUNES_10 = datetime(2026, 11, 30, 10, 0)


@pytest.fixture
def repo():
    return RepositorioEnMemoria()


@pytest.fixture
def espia():
    return NotificadorEspia()


@pytest.fixture
def reloj():
    return RelojFijo(AHORA)


@pytest.fixture
def reservar(repo, espia, reloj):
    return ReservarCita(repo, espia, reloj)


@pytest.fixture
def cancelar(repo, espia, reloj):
    return CancelarCita(repo, espia, reloj)


# --- Reservar ---------------------------------------------------------------------------


def test_reserva_asigna_primer_profesional_libre_y_notifica(reservar, espia):
    cita = reservar("Paciente Uno", "600 111 222", "dermatologia", LUNES_10)

    assert (cita.id, cita.profesional.nombre) == (1, "Dr. Pablo Santos")
    assert cita.fin == datetime(2026, 11, 30, 10, 30)
    assert espia.enviados == [
        (
            "600111222",
            "Cita confirmada",
            "ReservaSalud: cita de dermatologia el 30/11/2026 a las 10:00"
            " con Dr. Pablo Santos. Ref. 1",
        )
    ]


def test_segunda_reserva_a_la_misma_hora_va_al_siguiente(reservar):
    reservar("A", "600111222", "dermatologia", LUNES_10)

    assert reservar("B", "600111333", "dermatologia", LUNES_10).profesional.id == 5


def test_sin_profesionales_libres_lanza_sin_disponibilidad_y_no_notifica(reservar, espia):
    reservar("A", "600111222", "dermatologia", LUNES_10)
    reservar("B", "600111333", "dermatologia", LUNES_10)
    espia.enviados.clear()

    with pytest.raises(SinDisponibilidad, match="No hay profesionales libres"):
        reservar("C", "600111444", "dermatologia", LUNES_10)

    assert espia.enviados == []


def test_especialidad_sin_profesionales_lanza_sin_disponibilidad(reservar):
    # medicina_general existe en DURACIONES, pero el fake no tiene a nadie de esa especialidad.
    with pytest.raises(SinDisponibilidad):
        reservar("A", "600111222", "medicina_general", LUNES_10)


def test_reservar_en_el_pasado_depende_del_reloj_inyectado(repo, espia):
    reservar = ReservarCita(repo, espia, RelojFijo(datetime(2026, 11, 30, 10, 0, 1)))

    with pytest.raises(DatosNoValidos, match="No se puede reservar en el pasado"):
        reservar("A", "600111222", "dermatologia", LUNES_10)


def test_reservar_justo_en_el_instante_actual_se_permite(repo, espia):
    reservar = ReservarCita(repo, espia, RelojFijo(INICIO_LUNES_10))

    assert reservar("A", "600111222", "dermatologia", LUNES_10).id == 1


# --- Cancelar ---------------------------------------------------------------------------


def test_cancelar_cita_inexistente_lanza_cita_no_encontrada(cancelar, espia):
    with pytest.raises(CitaNoEncontrada, match="La cita no existe"):
        cancelar(99)

    assert espia.enviados == []


def test_cancelar_marca_la_cita_y_envia_sms(reservar, cancelar, repo, espia):
    cita = reservar("A", "+34600111222", "cardiologia", LUNES_10)
    espia.enviados.clear()

    cancelar(cita.id)

    assert repo.obtener(cita.id).estado == "cancelada"
    assert espia.enviados == [
        (
            "+34600111222",
            "Cita cancelada",
            "ReservaSalud: se ha cancelado su cita de cardiologia del 30/11/2026"
            " a las 10:00. Ref. 1",
        )
    ]


def test_cancelar_dos_veces_lanza_operacion_no_permitida(reservar, cancelar):
    cita = reservar("A", "600111222", "dermatologia", LUNES_10)
    cancelar(cita.id)

    with pytest.raises(OperacionNoPermitida, match="ya estaba cancelada"):
        cancelar(cita.id)


def test_cancelar_cita_pasada_lanza_operacion_no_permitida(reservar, cancelar, reloj, espia):
    cita = reservar("A", "600111222", "dermatologia", LUNES_10)
    espia.enviados.clear()
    reloj.momento = INICIO_LUNES_10 + timedelta(minutes=1)

    with pytest.raises(OperacionNoPermitida, match="La cita ya ha pasado"):
        cancelar(cita.id)

    assert espia.enviados == []


@pytest.mark.parametrize(
    ("antelacion", "permitida"),
    [
        (timedelta(hours=24, minutes=1), True),
        (timedelta(hours=24), True),  # la regla usa «<»: exactamente 24 h se permite
        (timedelta(hours=23, minutes=59), False),
    ],
    ids=["24h01m", "24h00m", "23h59m"],
)
def test_regla_de_las_24_horas_valores_limite(reservar, cancelar, reloj, antelacion, permitida):
    cita = reservar("A", "600111222", "dermatologia", LUNES_10)
    reloj.momento = INICIO_LUNES_10 - antelacion

    if permitida:
        assert cancelar(cita.id).estado == "cancelada"
    else:
        with pytest.raises(OperacionNoPermitida, match="24 horas de antelación"):
            cancelar(cita.id)


# --- Historial --------------------------------------------------------------------------


def test_historial_normaliza_espacios_y_ordena_por_fecha(reservar, repo):
    reservar("A", "600111222", "dermatologia", "2026-12-01T12:00:00")
    reservar("A", "600111222", "cardiologia", LUNES_10)
    reservar("B", "600111333", "dermatologia", LUNES_10)

    citas = ConsultarHistorial(repo)("600 111 222")

    assert [(c.especialidad, c.inicio) for c in citas] == [
        ("cardiologia", INICIO_LUNES_10),
        ("dermatologia", datetime(2026, 12, 1, 12, 0)),
    ]
