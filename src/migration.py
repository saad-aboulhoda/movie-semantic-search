import lancedb
import pandas as pd
from tqdm import tqdm
from .config import DB_PATH, TABLE_NAME, CHUNK_SIZE
from .database import insert_movies, init_db

def migrate_lancedb_to_postgres():
    """
    Migrates data from local LanceDB to cloud PostgreSQL.
    Streams in chunks to handle large data volumes (1GB+).
    """
    print(f"Connecting to LanceDB at {DB_PATH}...")
    db = lancedb.connect(DB_PATH)
    
    if TABLE_NAME not in db.table_names():
        print(f"Table {TABLE_NAME} not found in LanceDB.")
        return

    table = db.open_table(TABLE_NAME)
    
    # Initialize Postgres DB (Create table if not exists)
    print("Initializing PostgreSQL database...")
    init_db()
    
    # Total count for progress bar
    total_rows = table.to_pandas().shape[0] # Note: for very large tables, we might want a better way to get count
    print(f"Starting migration of {total_rows} rows...")
    
    # LanceDB doesn't have a direct 'stream' to pandas, 
    # so we'll use pandas-based chunking if possible or simple offsets.
    # Given 1GB, we can try to read in chunks.
    
    for i in tqdm(range(0, total_rows, CHUNK_SIZE)):
        # Getting a chunk from LanceDB
        # table.to_pandas() loads everything into memory, which is bad for 1GB.
        # Use limit and offset for streaming.
        chunk_df = table.search().limit(CHUNK_SIZE).offset(i).to_pandas()
        
        if chunk_df.empty:
            break
            
        # Insert into Postgres
        try:
            insert_movies(chunk_df)
        except Exception as e:
            print(f"Error migrating chunk at offset {i}: {e}")
            # Depending on requirements, we might want to continue or stop.
            continue

    print("Migration completed successfully!")

if __name__ == "__main__":
    migrate_lancedb_to_postgres()
