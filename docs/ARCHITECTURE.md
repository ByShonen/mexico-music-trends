# Arquitectura del Pipeline ETL

## Flujo de datos

```
Last.fm API  -->  extract.py  -->  transform.py  -->  load.py  -->  SQLite
                    |                   |                |
                    |   tracks crudos   |  DataFrame     |  tabla tracks
                    |   artistas        |  limpio con    |  tabla generos
                    |   tags            |  generos       |
                    |   generos         |                |
                    v                   v                v
              list[dict]          pd.DataFrame      data/mexico.db
```

## Modulos

### extract.py — Solo extrae

Cuatro funciones que hacen requests HTTP a Last.fm y devuelven datos crudos:

| Funcion                  | Endpoint API             | Retorna        |
| ------------------------ | ------------------------ | -------------- |
| `extraer_top_tracks`     | `geo.gettoptracks`       | `list[dict]`   |
| `extraer_top_artistas`   | `geo.gettopartists`      | `list[dict]`   |
| `extraer_tags_artista`   | `artist.gettoptags`      | `list[dict]`   |
| `extraer_generos_globales` | `chart.gettoptags`     | `list[str]`    |

Todas leen `LASTFM_API_KEY` del entorno. No transforman ni guardan datos.

### transform.py — Solo transforma

Cin funciones que toman datos crudos y devuelven DataFrames limpios:

| Funcion                  | Entrada              | Salida           | Que hace                                      |
| ------------------------ | -------------------- | ---------------- | --------------------------------------------- |
| `limpiar_tracks`         | `list[dict]`         | `pd.DataFrame`   | Extrae campos relevantes, castea tipos        |
| `enriquecer_con_generos` | `DataFrame`          | `pd.DataFrame`   | Agrega columna `generos` por artista          |
| `filtrar_generos`        | `DataFrame`          | `pd.DataFrame`   | Elimina tags ruidosos contra lista blanca     |
| `normalizar_generos`     | `DataFrame`          | `pd.DataFrame`   | Minusculas, dedup, fusiona variaciones        |
| `contar_generos`         | `DataFrame`          | `pd.DataFrame`   | Agrega por genero: total_artistas, total_oyentes |

### load.py — Solo guarda

Dos funciones que persisten DataFrames en SQLite:

| Funcion           | Tabla       | Notas                                    |
| ----------------- | ----------- | ---------------------------------------- |
| `guardar_tracks`  | `tracks`    | Serializa `generos` a JSON string        |
| `guardar_generos` | `generos`   | DataFrame directo                        |

Ambas crean el directorio `data/` si no existe y usan `if_exists="replace"`.

### pipeline.py — Orquestador

Ejecuta el flujo completo en orden:

1. Carga variables de entorno con `dotenv`
2. Extrae top tracks y generos globales
3. Limpia, enriquece con generos, filtra y normaliza
4. Cuenta generos populares
5. Guarda en `data/{pais}.db`

## Endpoints de Last.fm

| Metodo             | Documentacion                                      |
| ------------------ | -------------------------------------------------- |
| `geo.gettoptracks` | https://www.last.fm/api/show/geo.gettoptracks      |
| `geo.gettopartists`| https://www.last.fm/api/show/geo.gettopartists     |
| `artist.gettoptags`| https://www.last.fm/api/show/artist.gettoptags     |
| `chart.gettoptags` | https://www.last.fm/api/show/chart.gettoptags      |

Base URL: `http://ws.audioscrobbler.com/2.0/`

## Schema de la base de datos

### Tabla `tracks`

| Columna      | Tipo    | Descripcion                              |
| ------------ | ------- | ---------------------------------------- |
| `track`      | TEXT    | Nombre de la cancion                     |
| `artista`    | TEXT    | Nombre del artista                       |
| `artist_mbid`| TEXT    | MusicBrainz ID del artista (nullable)    |
| `oyentes`    | INTEGER | Cantidad de oyentes                      |
| `url`        | TEXT    | URL en Last.fm                           |
| `rank`       | INTEGER | Posicion en el ranking                   |
| `generos`    | TEXT    | Lista de generos serializada como JSON   |

### Tabla `generos`

| Columna          | Tipo    | Descripcion                    |
| ---------------- | ------- | ------------------------------ |
| `genero`         | TEXT    | Nombre del genero normalizado  |
| `total_artistas` | INTEGER | Artistas unicos en este genero |
| `total_oyentes`  | INTEGER | Suma de oyentes                |
