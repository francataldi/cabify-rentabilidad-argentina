import pytest

scraper = pytest.importorskip("src.scraper")


def test_id_desde_url_con_guion():
    url = "https://auto.mercadolibre.com.ar/MLA-1512345678-fiat-cronos-13-drive-_JM"
    assert scraper.id_desde_url(url) == "MLA1512345678"


def test_id_desde_url_sin_guion():
    assert scraper.id_desde_url("https://articulo.mercadolibre.com.ar/MLA987654321") == "MLA987654321"


def test_id_desde_url_sin_id():
    assert scraper.id_desde_url("https://autos.mercadolibre.com.ar/fiat/cronos/") is None
    assert scraper.id_desde_url(None) is None
