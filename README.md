# 🎬 Movie Semantic Search

[![CI](https://github.com/saad-aboulhoda/movie-semantic-search/actions/workflows/ci.yml/badge.svg)](https://github.com/saad-aboulhoda/movie-semantic-search/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB)
![pgvector](https://img.shields.io/badge/PostgreSQL-pgvector-336791)
![Airflow](https://img.shields.io/badge/Apache-Airflow-017CEE)

**Search movies by meaning, not keywords.** Ask for *"a heist that goes wrong in space"* or *"movies like Iron Man"*
and get the closest matches by plot, genre and director.

A daily **Airflow** pipeline downloads the TMDB movie dataset, cleans it, turns each movie into an embedding with
**Azure OpenAI**, and stores it in **PostgreSQL + pgvector**. Search runs as a nearest-neighbour query in the database.

## How it works

```mermaid
flowchart LR
    K[Kaggle: TMDB daily dataset] --> C[Clean<br/>released, has overview,<br/>minimum votes]
    C --> T[Build text<br/>title + genres + director + overview]
    T --> E[Azure OpenAI embeddings<br/>text-embedding-3-small, 1536-d]
    E --> P[(PostgreSQL + pgvector)]
    Q[search / similar CLI] -- "embed query" --> E
    Q -- "ORDER BY vector <=> query" --> P
    A[Airflow DAG, daily] -.runs.-> K
```

- **Cleaning** (`src/cleaning.py`): keeps released movies that have an overview and at least 10 TMDB votes or 100 IMDb votes.
- **Embedding** (`src/embedding.py`): batches of 1,000 texts with retries; the large CSV is streamed in chunks so it fits in an Airflow worker.
- **Search** (`src/search.py`): cosine distance (`<=>`) in pgvector, fully parameterised SQL.
  "Similar to *title*" reuses the movie's stored vector, so it needs no extra API call, and excludes the movie itself.
- **Migration** (`src/migration.py`): moves an earlier LanceDB prototype into PostgreSQL.

## Usage

```bash
pip install -r requirements.txt
cp .env.example .env          # Azure OpenAI + PostgreSQL settings
python main.py init-db        # creates the pgvector extension and table
```

Load data with the Airflow DAG in `dags/` (daily schedule) or migrate an existing LanceDB store with `python main.py migrate`. Then:

```bash
python main.py search "a heist that goes wrong in space" -k 5
python main.py similar "Iron Man"
```

## Tests

```bash
python -m pytest
```

Unit tests cover the cleaning rules and the search queries (with a fake database and embedding model), so they run in CI
without credentials.

## Project structure

```
src/        cleaning, embedding, database, search, migration, config
dags/       Airflow DAG for daily ingestion
tests/      pytest unit tests
*.ipynb     exploration notebooks from the LanceDB prototype
```

## Next steps

- An HNSW index on the vector column for faster search at scale
- Answer generation on top of retrieval: recommendations explained by an LLM, with the matched movies as sources
- A small evaluation set to compare embedding models

## License

[MIT](LICENSE)
