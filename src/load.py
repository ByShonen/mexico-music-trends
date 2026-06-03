"""
load.py
Responsabilidad: tomar DataFrames ya transformados y guardarlos en SQLite.
NO extrae, NO transforma. Solo guarda.
"""

import json
import sqlite3
import pandas as pd
from pathlib import Path


def guardar_tracks(df: pd.DataFrame, db_path: str = "data/mexico.db"):
    """
    Guarda el DataFrame de tracks en una tabla SQLite.

    Args:
        df: DataFrame con tracks ya procesados
        db_path: ruta al archivo .db (default: data/mexico.db)
    """
    # Asegurarse de que el directorio existe
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    # SQLite no entiende listas de Python → las convertimos a JSON string
    df = df.copy()
    if "generos" in df.columns:
        df["generos"] = df["generos"].apply(json.dumps)

    conn = sqlite3.connect(db_path)
    df.to_sql("tracks", conn, if_exists="replace", index=False)
    conn.close()

    print(f"✅ {len(df)} tracks guardados en {db_path}")


def guardar_generos(df: pd.DataFrame, db_path: str = "data/mexico.db"):
    """
    Guarda el DataFrame de géneros en una tabla SQLite.

    Args:
        df: DataFrame con géneros agregados
        db_path: ruta al archivo .db (default: data/mexico.db)
    """
    conn = sqlite3.connect(db_path)
    df.to_sql("generos", conn, if_exists="replace", index=False)
    conn.close()

    print(f"✅ {len(df)} géneros guardados en {db_path}")
