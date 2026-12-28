import requests
from streamlit.testing.v1 import AppTest


def sin_red(*args, **kwargs):
    raise requests.ConnectionError("sin red en los tests")


def test_el_dashboard_arranca_sin_errores_aunque_no_haya_red(monkeypatch):
    monkeypatch.setattr(requests, "get", sin_red)
    at = AppTest.from_file("../dashboard/app.py", default_timeout=120).run()
    assert not at.exception
    assert any("1,500" in c.value for c in at.caption)


def test_el_maximizador_da_el_mismo_ganador_que_el_notebook_05(monkeypatch):
    monkeypatch.setattr(requests, "get", sin_red)
    at = AppTest.from_file("../dashboard/app.py", default_timeout=120).run()
    assert at.metric[0].value == "VW Gol"


def test_muestra_cuantos_recuperan_como_vienen_y_con_gnc(monkeypatch):
    monkeypatch.setattr(requests, "get", sin_red)
    at = AppTest.from_file("../dashboard/app.py", default_timeout=120).run()
    assert any("**7 de 16**" in c.value and "**12 de 16**" in c.value for c in at.caption)
