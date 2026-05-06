import os
import zipfile
from kaggle.api.kaggle_api_extended import KaggleApi

def download_kaggle_dataset(dataset_slug: str, download_path: str):
    """
    Downloads a dataset from Kaggle.
    dataset_slug: e.g., 'asaniczka/tmdb-movies-dataset-2023-930k-movies'
    """
    api = KaggleApi()
    api.authenticate()
    
    print(f"Downloading dataset {dataset_slug} to {download_path}...")
    api.dataset_download_files(dataset_slug, path=download_path, unzip=True)
    
    # Identify the downloaded CSV file
    files = os.listdir(download_path)
    csv_files = [f for f in files if f.endswith('.csv')]
    
    if not csv_files:
        raise FileNotFoundError(f"No CSV file found in downloaded dataset {dataset_slug}")
    
    return os.path.join(download_path, csv_files[0])
