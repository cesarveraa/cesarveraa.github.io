# Portafolio de Cesar Vera

[Verlo en línea](https://cesarveraa.github.io/) · [In English](https://cesarveraa.github.io/en/)

![Portada del portafolio: siete letreros de minibús, uno por proyecto](estatico/img/portada.jpg)

Mi página personal, en español e inglés. La portada es el parabrisas de un minibús de La Paz: cada proyecto tiene su letrero de color, con el nombre estirado o angostado hasta llenar la tabla, como los pintan aquí.

Es un sitio estático, sin JavaScript. Un programa en Python lo arma a partir de unos archivos JSON y GitHub Actions lo publica con cada cambio en `main`.

## Verlo en tu computadora

Necesitas Python 3.13.

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python construir.py
.venv/bin/python -m http.server 8000 -d sitio
```

Queda en <http://localhost:8000>. Las pruebas se corren con `.venv/bin/pytest`.

## Cambiar el contenido

| Archivo | Qué tiene |
| --- | --- |
| `contenido/proyectos.json` | Los siete proyectos de los letreros |
| `contenido/demos.json` | Los proyectos que se prueban en el navegador |
| `contenido/pagina.json` | Presentación, experiencia, tecnologías y contacto |

Cada texto va en `es` y en `en`. Las imágenes van en `estatico/img/`: 1440 × 900 para los proyectos y 640 × 400 para las demos.

## Cómo se ajustan los letreros

La letra, Anybody, es variable: su ancho va de 50 a 150. `construir.py` mide cada nombre con HarfBuzz y busca el ancho con el que ocupa el 91 % de la tabla. Si ni el más angosto entra, reduce el tamaño. El resultado queda escrito en el HTML, así que el navegador no calcula nada.

## Letras

[Anybody](https://github.com/Etcetera-Type-Co/Anybody) y [Atkinson Hyperlegible Next](https://github.com/googlefonts/atkinson-hyperlegible-next), las dos con licencia SIL Open Font. Las licencias están en `estatico/letras/`.

## Contacto

Cesar Vera: [LinkedIn](https://www.linkedin.com/in/cesar-mateo-vera) · [cesar.vera.andrade@gmail.com](mailto:cesar.vera.andrade@gmail.com)
