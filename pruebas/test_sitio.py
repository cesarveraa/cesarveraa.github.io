import sys
from html.parser import HTMLParser
from pathlib import Path

import pytest

RAIZ = Path(__file__).parent.parent
sys.path.insert(0, str(RAIZ))

from construir import ANCHO_TEXTO, URL, Letra, construir  # noqa: E402

PAGINAS = ["index.html", "en/index.html", "404.html"]


class Lector(HTMLParser):
    def __init__(self, html: str):
        super().__init__()
        self.ids, self.enlaces, self.recursos, self.imagenes = [], [], [], []
        self.feed(html)

    def handle_starttag(self, etiqueta, atributos):
        a = dict(atributos)
        if "id" in a:
            self.ids.append(a["id"])
        if etiqueta == "a":
            self.enlaces.append(a["href"])
        if etiqueta == "img":
            self.imagenes.append(a)
            self.recursos.append(a["src"])
        if etiqueta == "link" and a["rel"] in ("icon", "preload", "stylesheet"):
            self.recursos.append(a["href"])
        if etiqueta == "meta" and a.get("property") == "og:image":
            self.recursos.append(a["content"])


@pytest.fixture(scope="session")
def sitio(tmp_path_factory):
    salida = tmp_path_factory.mktemp("sitio") / "salida"
    construir(salida)
    return salida


@pytest.mark.parametrize("pagina", PAGINAS)
def test_los_archivos_que_usa_la_pagina_existen(sitio, pagina):
    archivo = sitio / pagina
    for recurso in Lector(archivo.read_text(encoding="utf-8")).recursos:
        propio = recurso.startswith(URL)
        ruta = sitio / recurso.removeprefix(URL + "/") if propio else archivo.parent / recurso
        assert ruta.is_file(), recurso


@pytest.mark.parametrize("pagina", PAGINAS[:2])
def test_los_enlaces_internos_llegan_a_algun_lado(sitio, pagina):
    lector = Lector((sitio / pagina).read_text(encoding="utf-8"))
    assert len(lector.ids) == len(set(lector.ids))
    for enlace in lector.enlaces:
        if enlace.startswith("#"):
            assert enlace[1:] in lector.ids, enlace
        elif not enlace.startswith(("https://", "mailto:")):
            assert ((sitio / pagina).parent / enlace / "index.html").is_file(), enlace


def test_los_dos_idiomas_tienen_lo_mismo(sitio):
    es, en = (Lector((sitio / p).read_text(encoding="utf-8")) for p in PAGINAS[:2])
    assert es.ids == en.ids
    assert len(es.enlaces) == len(en.enlaces)
    assert all("alt" in i for i in es.imagenes + en.imagenes)


@pytest.mark.parametrize("nombre", ["EZTO", "BOLMI", "GREENFIELD VERDANT", "UN NOMBRE LARGUÍSIMO DE PROYECTO"])
def test_el_nombre_cabe_en_su_letrero(nombre):
    letra = Letra(RAIZ / "estatico/letras/anybody.woff2")
    ajuste = letra.ajustar(nombre)
    assert letra.ancho(nombre, ajuste["estirado"]) * ajuste["tamano"] <= ANCHO_TEXTO + 0.5
