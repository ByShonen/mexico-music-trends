"""
extract.py
Un solo trabajo: traer datos de la API de Last.fm y devolverlos como listas de diccionarios.
NO transforma, NO guarda. Solo extrae.
"""

import os
import requests

# ──────────────────────────────────────────
# 1. TRAER TOP TRACKS DE UN PAÍS
# ──────────────────────────────────────────

def extraer_top_tracks(country: str) -> list[dict]:
    """
    Trae los top tracks de un país desde Last.fm.

    Args:
        country: nombre del país en inglés (ej: "mexico", "argentina")

    Returns:
        list[dict]: lista de tracks, cada uno con name, artist, playcount, etc.

    Raises:
        Exception: si la API falla o devuelve error.
    """

    # La API key se lee del entorno.
    # Esto es importante: NUNCA hardcodees keys en el código.
    api_key = os.getenv("LASTFM_API_KEY")
    if not api_key:
        raise ValueError("Falta la variable de entorno LASTFM_API_KEY")

    # Armamos la URL con los parámetros que necesita la API
    url = "http://ws.audioscrobbler.com/2.0/"
    parametros = {
        "method": "geo.gettoptracks",
        "country": country,
        "api_key": api_key,
        "format": "json",
    }

    # Hacemos el request GET
    respuesta = requests.get(url, params=parametros)

    # Si la API respondió con error, explotamos acá con un mensaje claro
    if respuesta.status_code != 200:
        raise Exception(
            f"Error al llamar a Last.fm: {respuesta.status_code} - {respuesta.text}"
        )

    # Convertimos la respuesta JSON a un diccionario de Python
    datos = respuesta.json()

    # La estructura de la respuesta es:
    # { "tracks": { "track": [ { "name": "...", "artist": {...}, ... }, ... ] } }
    tracks = datos["tracks"]["track"]

    return tracks


# ──────────────────────────────────────────
# 2. TRAER TOP ARTISTAS DE UN PAÍS
# ──────────────────────────────────────────

def extraer_top_artistas(country: str) -> list[dict]:
    """
    Trae los top artistas de un país desde Last.fm.
    """

    api_key = os.getenv("LASTFM_API_KEY")
    if not api_key:
        raise ValueError("Falta la variable de entorno LASTFM_API_KEY")

    url = "http://ws.audioscrobbler.com/2.0/"
    parametros = {
        "method": "geo.gettopartists",
        "country": country,
        "api_key": api_key,
        "format": "json",
    }

    respuesta = requests.get(url, params=parametros)
    if respuesta.status_code != 200:
        raise Exception(
            f"Error al llamar a Last.fm: {respuesta.status_code} - {respuesta.text}"
        )

    datos = respuesta.json()
    artistas = datos["topartists"]["artist"]
    return artistas


# ──────────────────────────────────────────
# 3. TRAER LOS GÉNEROS (TAGS) DE UN ARTISTA
# ──────────────────────────────────────────

def extraer_tags_artista(artist: str, mbid: str = None) -> list[dict]:
    """
    Trae los tags (géneros) de un artista específico desde Last.fm.
    """

    api_key = os.getenv("LASTFM_API_KEY")
    if not api_key:
        raise ValueError("Falta la variable de entorno LASTFM_API_KEY")

    url = "http://ws.audioscrobbler.com/2.0/"
    parametros = {
        "method": "artist.gettoptags",
        "artist": artist,
        "api_key": api_key,
        "format": "json",
    }

    respuesta = requests.get(url, params=parametros)

    if respuesta.status_code != 200:
        raise Exception(
            f"Error al obtener tags de {artist}: {respuesta.status_code}"
        )

    datos = respuesta.json()
    # La respuesta tiene: { "toptags": { "tag": [ { "name": "rock", "count": 100 }, ... ] } }
    tags = datos["toptags"]["tag"]
    return tags


# ──────────────────────────────────────────
# 4. TRAER GÉNEROS GLOBALES (limpieza)
# ──────────────────────────────────────────

def extraer_generos_globales(limit: int = 50) -> list[str]:
    """
    Trae los tags más usados globalmente en Last.fm.
    Esto nos sirve como "lista blanca" para filtrar géneros válidos.

    Args:
        limit: cantidad de tags a traer (default 50)

    Returns:
        list[str]: nombres de los tags/géneros
    """

    api_key = os.getenv("LASTFM_API_KEY")
    if not api_key:
        raise ValueError("Falta la variable de entorno LASTFM_API_KEY")

    url = "http://ws.audioscrobbler.com/2.0/"
    parametros = {
        "method": "chart.gettoptags",
        "limit": limit,
        "api_key": api_key,
        "format": "json",
    }

    respuesta = requests.get(url, params=parametros)
    if respuesta.status_code != 200:
        raise Exception(
            f"Error al obtener tags globales: {respuesta.status_code}"
        )

    datos = respuesta.json()
    tags = datos["tags"]["tag"]

    # Devolvemos solo los nombres, en minúscula para comparar después
    return [t["name"].lower() for t in tags]
