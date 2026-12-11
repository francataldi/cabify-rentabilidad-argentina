import requests

from src import tipo_cambio
from src.tipo_cambio import TIPO_CAMBIO_REFERENCIA, get_tipo_cambio


class RespuestaFalsa:
    def __init__(self, valor):
        self.text = "".join(f'<div class="val">${v}</div>' for v in ["1", "2", "3", "4", "5", valor])


def test_sin_red_usa_el_respaldo(monkeypatch):
    def sin_red(*args, **kwargs):
        raise requests.ConnectionError("sin red en los tests")

    monkeypatch.setattr(tipo_cambio.requests, "get", sin_red)
    assert get_tipo_cambio() == TIPO_CAMBIO_REFERENCIA


def test_lee_el_blue_con_formato_argentino(monkeypatch):
    monkeypatch.setattr(tipo_cambio.requests, "get", lambda *a, **k: RespuestaFalsa("1.465,50"))
    assert get_tipo_cambio() == 1465.5


def test_un_valor_absurdo_cae_al_respaldo(monkeypatch):
    monkeypatch.setattr(tipo_cambio.requests, "get", lambda *a, **k: RespuestaFalsa("3"))
    assert get_tipo_cambio() == TIPO_CAMBIO_REFERENCIA
