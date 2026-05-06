import os
from dotenv import load_dotenv

load_dotenv()

# Azure OpenAI Configuration
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-01")
AZURE_DEPLOYMENT_NAME = os.getenv("AZURE_DEPLOYMENT_NAME", "text-embedding-3-small")

# PostgreSQL Configuration
POSTGRES_HOST = os.getenv("POSTGRES_HOST")
POSTGRES_DATABASE = os.getenv("POSTGRES_DATABASE")
POSTGRES_USERNAME = os.getenv("POSTGRES_USERNAME")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")

# Kaggle Configuration
KAGGLE_DATASET = os.getenv("KAGGLE_DATASET", "alanvourch/tmdb-movies-daily-updates")
DOWNLOAD_DIR = os.getenv("DOWNLOAD_DIR", "/tmp/kaggle_data")

# Pipeline Configuration
CHUNK_SIZE = 500
CSV_PATH = os.path.join(os.path.dirname(__file__), "..", "TMDB_all_movies.csv")
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "movie-vector-db")
TABLE_NAME = "movies"
