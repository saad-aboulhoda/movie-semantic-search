from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import pandas as pd
import os
import sys
import logging

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config import KAGGLE_DATASET, DOWNLOAD_DIR, CHUNK_SIZE
from src.kaggle_utils import download_kaggle_dataset
from src.cleaning import clean_movie_data, prepare_text_for_embedding
from src.embedding import get_embeddings_model
from src.database import insert_movies, init_db

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2026, 5, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=10),
}

def fetch_data(**context):
    if not os.path.exists(DOWNLOAD_DIR):
        os.makedirs(DOWNLOAD_DIR)
    csv_path = download_kaggle_dataset(KAGGLE_DATASET, DOWNLOAD_DIR)
    context['ti'].xcom_push(key='csv_path', value=csv_path)

def process_and_load(**context):
    csv_path = context['ti'].xcom_pull(key='csv_path', task_ids='fetch_kaggle_data')
    
    # Initialize DB (BIGINT schema)
    init_db(drop_existing=False) 
    
    print(f"Loading data from {csv_path}...")
    # Using chunksize to handle large 1GB+ files in Airflow workers
    cols_to_use = ['title', 'overview', 'genres', 'director', 'vote_count', 'status', 'imdb_votes']
    
    embeddings_model = get_embeddings_model()
    
    chunk_iter = pd.read_csv(csv_path, usecols=cols_to_use, chunksize=CHUNK_SIZE, low_memory=False)
    
    for i, chunk in enumerate(chunk_iter):
        logging.info(f"Processing chunk {i}...")
        
        # 1. Clean
        df_cleaned = clean_movie_data(chunk)
        if df_cleaned.empty:
            continue
            
        # 2. Embed
        try:
            texts = df_cleaned.apply(prepare_text_for_embedding, axis=1).tolist()
            vectors = embeddings_model.embed_documents(texts)
            df_cleaned['vector'] = vectors
            
            # 3. Load to Postgres
            insert_movies(df_cleaned)
        except Exception as e:
            logging.error(f"Error processing chunk {i}: {e}")
            continue

with DAG(
    'kaggle_movie_embedding_pipeline',
    default_args=default_args,
    description='Fetch from Kaggle, Clean, Embed and Load to Azure Postgres',
    schedule_interval='@daily',
    catchup=False
) as dag:

    t1 = PythonOperator(
        task_id='fetch_kaggle_data',
        python_callable=fetch_data,
    )

    t2 = PythonOperator(
        task_id='clean_embed_load',
        python_callable=process_and_load,
    )

    t1 >> t2
