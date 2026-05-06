import pandas as pd

def clean_movie_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans movie data according to predefined rules:
    - Must have an overview
    - Must have at least 10 TMDB votes OR 100 IMDB votes
    - Status must be 'Released'
    """
    # Create a copy to avoid SettingWithCopyWarning
    df = df.copy()
    
    # Must have an overview
    df = df.dropna(subset=['overview'])
    df = df[df['overview'].str.strip() != ""]
    
    # Must have some popularity
    # Keeping movies with at least 10 TMDB votes OR 100 IMDB votes
    df = df[(df['vote_count'] > 10) | (df['imdb_votes'] > 100)]
    
    # Must have 'Released' status
    df = df[df['status'] == 'Released']
    
    return df

def prepare_text_for_embedding(row):
    """
    Combines metadata into a single string for embedding.
    """
    def safe_str(val):
        return str(val) if pd.notna(val) and str(val).strip() != "" else "Unknown"

    return (f"Title: {safe_str(row['title'])}. "
            f"Genres: {safe_str(row['genres'])}. "
            f"Director: {safe_str(row['director'])}. "
            f"Overview: {safe_str(row['overview'])}")
