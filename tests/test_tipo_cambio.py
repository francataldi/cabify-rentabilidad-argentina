import requests

from src import tipo_cambio
from src.tipo_cambio import TIPO_CAMBIO_REFERENCIA, get_tipo_cambio


def bloque(nombre, compra, venta):
    return f"""
    <div class="tile is-child">
      <a class="titleText" href="#">{nombre}</a>
      <div class="values">
        <div class="compra"><div class="label">Compra</div><div class="val">${compra}</div></div>
        <div class="venta"><div class="label">Venta</div><div class="venta-wrapper"><div class="val">${venta}</div></div></div>
      </div>
    </div>"""


BLUE = bloque("Dólar blue", "1.445,50", "1.465,50")
OFICIAL = bloque("Dólar Oficial", "1.605", "1.655")


def simular_pagina(monkeypatch, html):
    class RespuestaFalsa:
        text = html

    monkeypatch.setattr(tipo_cambio.requests, "get", lambda *a, **k: RespuestaFalsa())


def test_sin_red_usa_el_respaldo(monkeypatch):
    def sin_red(*args, **kwargs):
        raise requests.ConnectionError("sin red en los tests")

    monkeypatch.setattr(tipo_cambio.requests, "get", sin_red)
    assert get_tipo_cambio() == TIPO_CAMBIO_REFERENCIA


def test_lee_la_venta_del_blue_y_no_la_del_oficial(monkeypatch):
    simular_pagina(monkeypatch, BLUE + BLUE + OFICIAL)
    assert get_tipo_cambio() == 1465.5


def test_encuentra_el_blue_aunque_cambie_el_orden(monkeypatch):
    simular_pagina(monkeypatch, OFICIAL + BLUE)
    assert get_tipo_cambio() == 1465.5


def test_si_no_esta_el_blue_no_usa_otro_dolar(monkeypatch):
    simular_pagina(monkeypatch, OFICIAL * 3)
    assert get_tipo_cambio() == TIPO_CAMBIO_REFERENCIA


def test_un_valor_absurdo_cae_al_respaldo(monkeypatch):
    simular_pagina(monkeypatch, bloque("Dólar blue", "2", "3") + OFICIAL)
    assert get_tipo_cambio() == TIPO_CAMBIO_REFERENCIA
