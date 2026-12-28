import requests
from bs4 import BeautifulSoup

TIPO_CAMBIO_REFERENCIA = 1530.0
TIPO_CAMBIO_AVISOS = 1400.0
RANGO_PLAUSIBLE = (100.0, 100_000.0)


def get_tipo_cambio(respaldo=TIPO_CAMBIO_REFERENCIA):
    try:
        response = requests.get("https://dolarhoy.com/", headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")
        titulo = soup.find("a", class_="titleText", string=lambda t: t and t.strip().lower() == "dólar blue")
        if titulo is None:
            raise ValueError("no encontré el bloque 'Dólar blue'")
        venta = titulo.parent.select_one(".venta .val")
        venta_blue = float(venta.text.strip().replace("$", "").replace(".", "").replace(",", "."))
    except Exception as e:
        print(f"No pude leer el dólar blue de dolarhoy.com ({e}); uso el valor de respaldo ${respaldo:,.0f}")
        return respaldo

    if not RANGO_PLAUSIBLE[0] <= venta_blue <= RANGO_PLAUSIBLE[1]:
        print(f"El dólar blue leído (${venta_blue:,.0f}) no es plausible; uso el valor de respaldo ${respaldo:,.0f}")
        return respaldo

    return venta_blue


if __name__ == "__main__":
    print(f"Dólar blue (venta): ${get_tipo_cambio():,.0f}")
