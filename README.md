# Movie Data Pipeline

Professional data pipeline for cleaning, embedding, and storing movie metadata in PostgreSQL with `pgvector`.

## Features
- **Modular Design:** Clean separation of concerns (cleaning, embedding, database).
- **PostgreSQL + pgvector:** Vector-native storage in the cloud.
- **Airflow Ready:** Automated daily updates via DAGs.
- **Migration Tool:** Built-in script to migrate from LanceDB to PostgreSQL.

## Project Structure
- `src/`: Core logic (cleaning, embedding, database, config).
- `dags/`: Airflow DAG definitions.
- `main.py`: CLI for manual operations.
- `.env`: Cloud credentials (not committed).

## Setup
1.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
2.  **Configure Environment:**
    Update the `.env` file with your Azure PostgreSQL and Azure OpenAI credentials.
3.  **Initialize Database:**
    ```bash
    python main.py init-db
    ```

## Usage
### Migration
To migrate existing data from LanceDB to PostgreSQL:
```bash
python main.py migrate
```

### Daily Updates (Airflow)
Copy the contents of the `dags/` folder to your Airflow `dags` directory. Ensure the `src` folder is accessible in the Airflow Python path.

## Development
Run tests:
```bash
pytest tests/
```
