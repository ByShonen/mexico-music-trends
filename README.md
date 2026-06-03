# Mexico Music Trends

Pipeline ETL que extrae, transforma y visualiza datos de musica en Mexico usando la API de Last.fm.

## Que hace este proyecto

1. **Extrae** los top tracks y artistas de Mexico desde la API de Last.fm
2. **Transforma** los datos con Pandas: limpia, enriquece con generos, filtra y normaliza
3. **Carga** los resultados en SQLite
4. **Visualiza** todo en un dashboard interactivo con Streamlit

## Arquitectura

```
                    +-----------------+
                    |   Last.fm API   |
                    +--------+--------+
                             |
                    +--------v--------+
                    |    extract.py   |
                    |  (4 funciones)  |
                    +--------+--------+
                             |
                    +--------v--------+
                    |  transform.py   |
                    |  (5 funciones)  |
                    +--------+--------+
                             |
                    +--------v--------+
                    |     load.py     |
                    |  (2 funciones)  |
                    +--------+--------+
                             |
                    +--------v--------+
                    |   SQLite (.db)  |
                    +--------+--------+
                             |
                    +--------v--------+
                    |  dashboard.py   |
                    |   (Streamlit)   |
                    +-----------------+
```

## Tech Stack

- **Python 3.11+**
- **requests** — llamadas HTTP a la API de Last.fm
- **Pandas** — transformacion y limpieza de datos
- **SQLite** — almacenamiento local
- **Streamlit** — dashboard interactivo
- **Plotly** — visualizaciones
- **python-dotenv** — manejo de variables de entorno

## Setup

### 1. Clonar el repositorio

```bash
git clone <url-del-repo>
cd mexico-music-trends
```

### 2. Crear entorno virtual e instalar dependencias

```bash
python -m venv .venv
source .venv/bin/activate   # Linux/Mac
pip install -r requirements.txt
```

### 3. Configurar la API key

Crear un archivo `.env` en la raiz del proyecto:

```
LASTFM_API_KEY=tu_api_key_aqui
```

Obtener una API key gratis en: https://www.last.fm/api/account/create

### 4. Ejecutar el pipeline ETL

```bash
cd src
python pipeline.py
```

Esto extrae datos de Last.fm, los transforma y guarda `data/mexico.db`.

### 5. Ejecutar el dashboard

```bash
cd src
streamlit run dashboard.py
```

Se abre en http://localhost:8501.

## Estructura del proyecto

```
mexico-music-trends/
├── .env                  # API key (no se commitea)
├── .gitignore
├── README.md
├── requirements.txt
├── data/
│   └── mexico.db         # Base de SQLite generada
├── docs/
│   └── ARCHITECTURE.md   # Documentacion tecnica
├── src/
│   ├── extract.py        # Extraccion de datos de Last.fm
│   ├── transform.py      # Limpieza, enriquecimiento, filtros
│   ├── load.py           # Persistencia en SQLite
│   ├── pipeline.py       # Orquestacion del ETL
│   └── dashboard.py      # Visualizacion con Streamlit
└── tests/                # Tests (a implementar)
```

## Que demuestra este proyecto

- **ETL pipeline** completo con separacion de responsabilidades (Extract / Transform / Load)
- **Consumo de API REST** con manejo de errores y autenticacion via env vars
- **Transformacion de datos** con Pandas: limpieza, enriquecimiento, normalizacion de categorias
- **Persistencia** en SQLite con serializacion JSON para datos anidados
- **Visualizacion interactiva** con Streamlit y Plotly (filtros, KPIs, graficos)
- **Configuracion profesional**: .env, .gitignore, requirements.txt, documentacion
