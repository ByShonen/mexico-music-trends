"""
transform.py
Responsabilidad: tomar datos crudos de extract.py, limpiarlos y enriquecerlos.
NO extrae, NO guarda. Solo transforma.
"""

import pandas as pd

# ──────────────────────────────────────────
# 1. LIMPIAR TRACKS CRUDOS
# ──────────────────────────────────────────

def limpiar_tracks(tracks: list[dict]) -> pd.DataFrame:
    """
    Toma la lista de tracks crudos de la API y devuelve un DataFrame limpio.
    """
    filas = []
    for t in tracks:
        filas.append({
            "track": t["name"],
            "artista": t["artist"]["name"],
            "artist_mbid": t["artist"].get("mbid"),
            "oyentes": int(t["listeners"]),          # convertimos string → int
            "url": t["url"],
            "rank": int(t["@attr"]["rank"]),
        })

    df = pd.DataFrame(filas)
    return df


# ──────────────────────────────────────────
# 2. ENRIQUECER CON GÉNEROS
# ──────────────────────────────────────────

def enriquecer_con_generos(df: pd.DataFrame, extract_tags_fn) -> pd.DataFrame:
    """
    Para cada artista, busca sus géneros (tags) y los agrega al DataFrame.

    Parámetros:
        df: DataFrame con columna 'artista'
        extract_tags_fn: función que recibe (artist_name) y devuelve lista de tags

    Devuelve:
        DataFrame con una columna extra 'generos' (lista de strings)
    """

    generos_por_artista = {}

    for artista in df["artista"].unique():
        print(f"  Buscando géneros para: {artista}...")
        try:
            tags = extract_tags_fn(artista)
            # Filtramos solo los tags relevantes (ignoramos los muy genéricos)
            generos = [t["name"] for t in tags if t["count"] > 0]
            generos_por_artista[artista] = generos
        except Exception as e:
            print(f"  ⚠ Error con {artista}: {e}")
            generos_por_artista[artista] = []

    df["generos"] = df["artista"].map(generos_por_artista)
    return df


# ──────────────────────────────────────────
# 3. FILTRAR GÉNEROS VÁLIDOS
# ──────────────────────────────────────────

def filtrar_generos(df: pd.DataFrame, generos_validos: list[str]) -> pd.DataFrame:
    """
    Filtra los tags ruidosos (nombres de artistas, países, etc.)
    contra una lista de géneros reconocidos.

    Args:
        df: DataFrame con columna 'generos' (lista de strings por fila)
        generos_validos: lista de géneros válidos (en minúscula)

    Returns:
        DataFrame con la columna 'generos' filtrada
    """
    generos_validos_set = set(generos_validos)

    def filtrar(lista_generos):
        return [g for g in lista_generos if g.lower() in generos_validos_set]

    df["generos"] = df["generos"].apply(filtrar)
    return df


def normalizar_generos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normaliza los géneros: minúscula, sin duplicados, sin espacios extra,
    y fusiona variaciones comunes (hip-hop = hip hop, r&b = rnb, etc.)
    """
    MAPEO = {
        "hip-hop": "hip hop",
        "hiphop": "hip hop",
        "r&b": "rnb",
        "r&b/soul": "rnb",
        "k-pop": "kpop",
        "k pop": "kpop",
        "korean pop": "kpop",
    }

    def norm(lista):
        vistos = set()
        resultado = []
        for g in lista:
            g_norm = g.lower().strip()
            g_norm = MAPEO.get(g_norm, g_norm)
            if g_norm not in vistos:
                vistos.add(g_norm)
                resultado.append(g_norm)
        return resultado

    df["generos"] = df["generos"].apply(norm)
    return df


# ──────────────────────────────────────────
# 4. CONTAR GÉNEROS POPULARES (VOS!)
# ──────────────────────────────────────────

def contar_generos(df: pd.DataFrame) -> pd.DataFrame:
    df_exploded = df.explode("generos")
    resultado = df_exploded.groupby("generos").agg(
        total_artistas=("artista", "nunique"),
        total_oyentes=("oyentes", "sum")
    ).reset_index().rename(columns={"generos": "genero"})
    resultado = resultado.sort_values("total_oyentes", ascending=False)
    return resultado

