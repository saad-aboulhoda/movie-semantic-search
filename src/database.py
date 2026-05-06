import psycopg2
from psycopg2.extras import execute_values
import numpy as np
import pandas as pd
from .config import (
    POSTGRES_HOST, POSTGRES_DATABASE, POSTGRES_USERNAME, 
    POSTGRES_PASSWORD, POSTGRES_PORT, TABLE_NAME
)

def get_connection():
    """
    Establishes a connection to the PostgreSQL database.
    """
    return psycopg2.connect(
        host=POSTGRES_HOST,
        database=POSTGRES_DATABASE,
        user=POSTGRES_USERNAME,
        password=POSTGRES_PASSWORD,
        port=POSTGRES_PORT
    )

def init_db(drop_existing=False):
    """
    Initializes the database: creates the pgvector extension and the movies table.
    """
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
        
        if drop_existing:
            cur.execute(f"DROP TABLE IF EXISTS {TABLE_NAME};")
            print(f"Dropped table {TABLE_NAME}")

        # Using BIGINT for vote_count and imdb_votes to avoid 'integer out of range' errors.
        create_table_query = f"""
        CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
            id SERIAL PRIMARY KEY,
            title TEXT,
            overview TEXT,
            genres TEXT,
            director TEXT,
            vote_count BIGINT,
            status TEXT,
            imdb_votes BIGINT,
            vector vector(1536)
        );
        """
        cur.execute(create_table_query)
        conn.commit()
    finally:
        cur.close()
        conn.close()

def insert_movies(df):
    """
    Inserts a DataFrame of movies into the PostgreSQL table.
    Expects 'vector' column to be a list or numpy array.
    """
    conn = get_connection()
    cur = conn.cursor()
    
    # Prepare data for execute_values
    cols = ['title', 'overview', 'genres', 'director', 'vote_count', 'status', 'imdb_votes', 'vector']
    
    data = []
    for _, row in df.iterrows():
        # Ensure vector is a list for psycopg2
        vector = row['vector']
        if isinstance(vector, np.ndarray):
            vector = vector.tolist()
        
        # Explicitly cast integers to handle floats/NaNs from Pandas
        def to_int(val):
            try:
                if pd.isna(val):
                    return None
                return int(val)
            except (ValueError, TypeError):
                return None

        data.append((
            str(row['title']) if pd.notna(row['title']) else None,
            str(row['overview']) if pd.notna(row['overview']) else None,
            str(row['genres']) if pd.notna(row['genres']) else None,
            str(row['director']) if pd.notna(row['director']) else None,
            to_int(row['vote_count']),
            str(row['status']) if pd.notna(row['status']) else None,
            to_int(row['imdb_votes']),
            vector
        ))

    query = f"INSERT INTO {TABLE_NAME} ({', '.join(cols)}) VALUES %s"
    
    try:
        execute_values(cur, query, data)
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cur.close()
        conn.close()
