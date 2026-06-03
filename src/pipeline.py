"""
pipeline.py
Orquesta el ETL completo: Extract → Transform → Load.
"""

import os
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()

from extract import extraer_top_tracks, extraer_tags_artista, extraer_generos_globales
from transform import limpiar_tracks, enriquecer_con_generos, filtrar_generos, normalizar_generos, contar_generos
from load import guardar_tracks, guardar_generos


def ejecutar(pais: str = "mexico"):
    """
    Ejecuta el pipeline ETL completo para un país.

    1. Extrae top tracks desde Last.fm
    2. Limpia y transforma los datos
    3. Enriquece con géneros de cada artista
    4. Filtra géneros válidos
    5. Cuenta géneros populares
    6. Guarda todo en SQLite
    """
    print(f"\n🎵 Pipeline ETL — Música en {pais.capitalize()}")
    print("=" * 50)

    # ── EXTRACT ──
    print("\n1️⃣ Extrayendo datos...")
    tracks = extraer_top_tracks(pais)
    print(f"   {len(tracks)} tracks obtenidos")

    generos_validos = extraer_generos_globales(100)
    print(f"   {len(generos_validos)} géneros de referencia cargados")

    # ── TRANSFORM ──
    print("\n2️⃣ Transformando datos...")
    df_tracks = limpiar_tracks(tracks)
    print(f"   DataFrame creado: {len(df_tracks)} filas")

    print("   Buscando géneros de cada artista...")
    df_tracks = enriquecer_con_generos(df_tracks, extraer_tags_artista)
    df_tracks = filtrar_generos(df_tracks, generos_validos)
    df_tracks = normalizar_generos(df_tracks)

    df_generos = contar_generos(df_tracks)
    print(f"   {len(df_generos)} géneros identificados")

    # ── LOAD ──
    print("\n3️⃣ Guardando datos...")
    db_path = f"data/{pais}.db"
    guardar_tracks(df_tracks, db_path)
    guardar_generos(df_generos, db_path)

    print("\n" + "=" * 50)
    print(f"✅ Pipeline completado. Datos en {db_path}")
    print("\nTop 5 géneros en", pais.capitalize() + ":")
    print(df_generos.head(5).to_string(index=False))


if __name__ == "__main__":
    ejecutar()
