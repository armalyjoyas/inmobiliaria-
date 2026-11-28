
from pathlib import Path
from bs4 import BeautifulSoup

from database import (
    crear_tabla,
    guardar_propiedad,
    guardar_fotografia
)


# Ruta principal del proyecto
BASE_DIR = Path(__file__).resolve().parents[1]

# Ubicación del catálogo HTML
ARCHIVO_HTML = BASE_DIR / "data" / "demo_catalogo.html"


# EXTRAER TEXTO
def obtener_texto(elemento, selector):

    resultado = elemento.select_one(selector)

    if resultado:
        return resultado.get_text(strip=True)

    return None


# EXTRAER NUMEROS
def obtener_numero(elemento, selector):

    valor = obtener_texto(elemento, selector)

    if valor and valor.isdigit():
        return int(valor)

    return None


# EXTRAER IMAGEN
def obtener_imagen(elemento):

    imagen = elemento.select_one("img.foto")

    if not imagen:
        return None

    ruta = imagen.get("src")

    if not ruta:
        return None

    if ruta.startswith("/static/"):
        return ruta.replace("/static/", "", 1)

    if ruta.startswith("static/"):
        return ruta.replace("static/", "", 1)

    return None


# SCRAPER PRINCIPAL
def extraer_propiedades():

    if not ARCHIVO_HTML.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo: {ARCHIVO_HTML}"
        )

    contenido = ARCHIVO_HTML.read_text(
        encoding="utf-8"
    )

    soup = BeautifulSoup(
        contenido,
        "html.parser"
    )

    propiedades = soup.select("article.propiedad")

    print("Propiedades encontradas:", len(propiedades))

    for propiedad in propiedades:

        datos = {

            "titulo": obtener_texto(
                propiedad, ".titulo"
            ),

            "precio": obtener_texto(
                propiedad, ".precio"
            ),

            "ubicacion": obtener_texto(
                propiedad, ".ubicacion"
            ),

            "descripcion": obtener_texto(
                propiedad, ".descripcion"
            ),

            "recamaras": obtener_numero(
                propiedad, ".recamaras"
            ),

            "banos": obtener_numero(
                propiedad, ".banos"
            ),

            "estacionamientos": obtener_numero(
                propiedad, ".estacionamientos"
            ),

            "superficie": obtener_texto(
                propiedad, ".superficie"
            ),

            "imagen_url": obtener_imagen(propiedad),

            "url_origen": propiedad.get("data-url")

        }

        if not datos["url_origen"]:
            print("Anuncio ignorado: falta identificador")
            continue

        # GUARDAR PROPIEDAD
        propiedad_id = guardar_propiedad(datos)

        print("\nPropiedad guardada:")
        print("ID:", propiedad_id)
        print("Título:", datos["titulo"])
        print("Precio:", datos["precio"])

        # GUARDAR FOTOGRAFIA
        if datos["imagen_url"]:

            guardar_fotografia(
                propiedad_id=propiedad_id,
                ruta_local=datos["imagen_url"],
                orden=0,
                es_principal=True
            )

            print(
                "Fotografía registrada:",
                datos["imagen_url"]
            )

        else:
            print("Esta propiedad no tiene fotografía.")

        print("-" * 40)


if __name__ == "__main__":

    crear_tabla()

    extraer_propiedades()
