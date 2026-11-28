
import requests
from bs4 import BeautifulSoup

def obtener_pagina(url):

    encabezados = {
        "User-Agent": "Mozilla/5.0 (compatible; ProyectoEducativo/1.0)"
    }

    respuesta = requests.get(
        url,
        headers=encabezados,
        timeout=15
    )

    respuesta.raise_for_status()

    soup = BeautifulSoup(
        respuesta.text,
        "html.parser"
    )

    return soup

def extraer_texto(elemento, selector):

    resultado = elemento.select_one(selector)

    if resultado:
        return resultado.get_text(" ", strip=True)

    return None

def extraer_imagen(elemento, selector):

    imagen = elemento.select_one(selector)

    if imagen:
        return imagen.get("src") or imagen.get("data-src")

    return None


import requests
from pathlib import Path
from urllib.parse import urlparse
import hashlib

CARPETA_IMAGENES = Path("static/images")

CARPETA_IMAGENES.mkdir(
    parents=True,
    exist_ok=True
)


def descargar_imagen(url):

    if not url:
        return None

    try:
        respuesta = requests.get(
            url,
            timeout=20
        )

        respuesta.raise_for_status()

        tipo = respuesta.headers.get(
            "Content-Type", ""
        ).split(";")[0].lower()

        extensiones = {
            "image/jpeg": ".jpg",
            "image/png": ".png",
            "image/webp": ".webp",
            "image/gif": ".gif"
        }

        extension = extensiones.get(tipo)

        if not extension:
            print("Formato de imagen no compatible")
            return None

        nombre = hashlib.sha256(
            url.encode("utf-8")
        ).hexdigest() + extension

        ruta = CARPETA_IMAGENES / nombre

        # Evitamos descargar nuevamente
        # una fotografía que ya existe.

        if not ruta.exists():

            ruta.write_bytes(respuesta.content)

            print("Imagen guardada:", nombre)

        return "images/" + nombre

    except requests.RequestException as error:

        print("Error descargando imagen:", error)

        return None
