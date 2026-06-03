"""
Tests para las funciones de transform.py.
Cada test verifica una función con datos falsos (sin llamar a la API).
"""

import pandas as pd
import pytest
import sys
import os

# Agregar src al path para importar los módulos
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from transform import limpiar_tracks, filtrar_generos, normalizar_generos, contar_generos


# ── DATOS FALSOS (fixtures) ──

@pytest.fixture
def tracks_crudos():
    """Simula lo que devuelve la API de Last.fm."""
    return [
        {
            "name": "Cancion A",
            "artist": {"name": "Artista 1", "mbid": "abc-123"},
            "listeners": "5000",
            "url": "https://last.fm/track-a",
            "@attr": {"rank": "0"},
        },
        {
            "name": "Cancion B",
            "artist": {"name": "Artista 2", "mbid": ""},
            "listeners": "3000",
            "url": "https://last.fm/track-b",
            "@attr": {"rank": "1"},
        },
    ]


@pytest.fixture
def df_con_generos():
    """Simula un DataFrame después de enriquecer_con_generos."""
    return pd.DataFrame(
        {
            "track": ["Cancion A", "Cancion B"],
            "artista": ["Artista 1", "Artista 2"],
            "oyentes": [5000, 3000],
            "generos": [
                ["pop", "Hip-Hop", "k-pop"],
                ["rock", "r&b", "bts"],
            ],
        }
    )


# ── TESTS ──


def test_limpiar_tracks_convierte_oyentes_a_int(tracks_crudos):
    """¿Se convierte 'listeners' de string a int?"""
    df = limpiar_tracks(tracks_crudos)
    assert df["oyentes"].dtype == int or df["oyentes"].dtype == "int64"
    assert df["oyentes"].iloc[0] == 5000


def test_limpiar_tracks_extrae_nombre_artista(tracks_crudos):
    """¿Se extrae el nombre del artista correctamente?"""
    df = limpiar_tracks(tracks_crudos)
    assert df["artista"].iloc[0] == "Artista 1"
    assert df["artista"].iloc[1] == "Artista 2"


def test_limpiar_tracks_extrae_rank(tracks_crudos):
    """¿Se convierte el rank de string a int?"""
    df = limpiar_tracks(tracks_crudos)
    assert df["rank"].iloc[0] == 0
    assert df["rank"].iloc[1] == 1


def test_limpiar_tracks_cantidad_correcta(tracks_crudos):
    """¿Se generan tantas filas como tracks se pasaron?"""
    df = limpiar_tracks(tracks_crudos)
    assert len(df) == 2


# ── TU TEST: completá ──


def test_filtrar_generos_elimina_generos_invalidos(df_con_generos):
    """¿Se eliminan los géneros que no están en la lista válida?"""
    generos_validos = ["pop", "rock", "hip hop", "rnb"]
    df_filtrado = filtrar_generos(df_con_generos, generos_validos)

    # "bts" NO debería aparecer (fue filtrado)
    assert "bts" not in df_filtrado["generos"].iloc[1]

    # "pop" SÍ debería aparecer en Artista 1
    assert "pop" in df_filtrado["generos"].iloc[0]

    # "Hip-Hop" NO debería aparecer (no está en la lista válida)
    assert "Hip-Hop" not in df_filtrado["generos"].iloc[0]


def test_normalizar_generos_fusiona_variaciones(df_con_generos):
    """¿Se fusionan variaciones del mismo género?"""
    df_norm = normalizar_generos(df_con_generos)

    generos_a1 = df_norm["generos"].iloc[0]  # Artista 1
    generos_a2 = df_norm["generos"].iloc[1]  # Artista 2

    # "Hip-Hop" se normalizó a "hip hop"
    assert "hip hop" in generos_a1
    assert "Hip-Hop" not in generos_a1

    # "k-pop" se normalizó a "kpop"
    assert "kpop" in generos_a1
    assert "k-pop" not in generos_a1

    # "r&b" se normalizó a "rnb"
    assert "rnb" in generos_a2
    assert "r&b" not in generos_a2

    # No hay duplicados
    assert len(generos_a1) == len(set(generos_a1))
    assert len(generos_a2) == len(set(generos_a2))


def test_contar_generos_agrupa_correctamente(df_con_generos):
    """¿Se agrupan y cuentan los géneros correctamente?"""
    resultado = contar_generos(df_con_generos)

    # Tiene las columnas esperadas
    assert "genero" in resultado.columns
    assert "total_artistas" in resultado.columns
    assert "total_oyentes" in resultado.columns

    # "pop" tiene 1 artista y 5000 oyentes
    pop = resultado[resultado["genero"] == "pop"]
    assert pop["total_artistas"].iloc[0] == 1
    assert pop["total_oyentes"].iloc[0] == 5000

    # Está ordenado por total_oyentes descendente
    assert resultado["total_oyentes"].is_monotonic_decreasing


def test_contar_generos_agrupa_correctamente(df_con_generos):
    """
    ¿Se agrupan y cuentan los géneros correctamente?

    Pasos:
    1. Llamá a contar_generos(df_con_generos)
    2. Verificá que el resultado tiene columnas: genero, total_artistas, total_oyentes
    3. Verificá que "pop" tiene total_artistas = 1 y total_oyentes = 5000
    4. Verificá que está ordenado por total_oyentes descendente
    """
    # --- COMPLETAR ---
    pass
