"""Arma el sitio en sitio/ a partir de contenido/, plantillas/ y estatico/."""

import json
import shutil
from datetime import date
from io import BytesIO
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont
from jinja2 import Environment, FileSystemLoader, StrictUndefined

RAIZ = Path(__file__).parent
SALIDA = RAIZ / "sitio"
URL = "https://cesarveraa.github.io"
IDIOMAS = {"es": "", "en": "en/"}

# Letreros: medidas en porcentaje del ancho de la tabla.
ANCHO_TEXTO = 91
TAMANO_MAXIMO = 21
PESO = 850
ESTIRADO = (50, 150)


def cargar(nombre: str):
    return json.loads((RAIZ / "contenido" / f"{nombre}.json").read_text(encoding="utf-8"))


class Letra:
    """Mide palabras con la letra variable de los letreros."""

    def __init__(self, archivo: Path):
        fuente = TTFont(archivo)
        fuente.flavor = None
        datos = BytesIO()
        fuente.save(datos)
        self.cara = hb.Face(datos.getvalue())

    def ancho(self, texto: str, estirado: float) -> float:
        """Ancho del texto en em."""
        fuente = hb.Font(self.cara)
        fuente.set_variations({"wdth": estirado, "wght": PESO})
        buf = hb.Buffer()
        buf.add_str(texto)
        buf.guess_segment_properties()
        hb.shape(fuente, buf)
        return sum(p.x_advance for p in buf.glyph_positions) / self.cara.upem

    def ajustar(self, texto: str) -> dict:
        """Estira o angosta la palabra para que llene la tabla, como en un letrero de minibús."""
        minimo, maximo = ESTIRADO
        buscado = ANCHO_TEXTO / TAMANO_MAXIMO
        if self.ancho(texto, minimo) >= buscado:
            return {"estirado": minimo, "tamano": round(ANCHO_TEXTO / self.ancho(texto, minimo), 2)}
        if self.ancho(texto, maximo) <= buscado:
            return {"estirado": maximo, "tamano": TAMANO_MAXIMO}
        for _ in range(20):
            medio = (minimo + maximo) / 2
            minimo, maximo = (medio, maximo) if self.ancho(texto, medio) < buscado else (minimo, medio)
        return {"estirado": round(minimo, 1), "tamano": TAMANO_MAXIMO}


def construir(salida: Path = SALIDA) -> None:
    pagina, proyectos, demos = cargar("pagina"), cargar("proyectos"), cargar("demos")
    letra = Letra(RAIZ / "estatico/letras/anybody.woff2")
    for proyecto in proyectos:
        proyecto["letrero"] = letra.ajustar(proyecto["nombre"].upper())

    if salida.exists():
        shutil.rmtree(salida)
    shutil.copytree(RAIZ / "estatico", salida)

    entorno = Environment(
        loader=FileSystemLoader(RAIZ / "plantillas"), autoescape=True, undefined=StrictUndefined, trim_blocks=True, lstrip_blocks=True
    )
    for idioma, carpeta in IDIOMAS.items():
        datos = {
            **pagina,
            "proyectos": proyectos,
            "demos": demos,
            "idioma": idioma,
            "base": "../" if carpeta else "",
            "otra": "../" if carpeta else "en/",
            "url": URL,
            "ruta": carpeta,
            "anio": date.today().year,
        }
        destino = salida / carpeta
        destino.mkdir(exist_ok=True)
        (destino / "index.html").write_text(entorno.get_template("inicio.html").render(datos), encoding="utf-8")
    (salida / "404.html").write_text(entorno.get_template("404.html").render({**pagina, "url": URL}), encoding="utf-8")


if __name__ == "__main__":
    construir()
    print(f"Listo: {SALIDA}/index.html")
