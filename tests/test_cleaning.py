import pandas as pd

from src.cleaning import clean_movie_data, prepare_text_for_embedding


def movie(**overrides):
    base = dict(title="Movie", overview="A plot.", genres="Drama", director="Someone",
                vote_count=50, imdb_votes=1000, status="Released")
    base.update(overrides)
    return base


def test_keeps_released_movies_with_an_overview_and_enough_votes():
    df = pd.DataFrame([movie()])
    assert len(clean_movie_data(df)) == 1


def test_drops_movies_without_an_overview():
    df = pd.DataFrame([movie(overview=None), movie(overview="   ")])
    assert clean_movie_data(df).empty


def test_drops_unpopular_and_unreleased_movies():
    df = pd.DataFrame([
        movie(title="obscure", vote_count=3, imdb_votes=20),
        movie(title="upcoming", status="Post Production"),
        movie(title="popular on imdb only", vote_count=0, imdb_votes=500),
    ])
    assert list(clean_movie_data(df)["title"]) == ["popular on imdb only"]


def test_does_not_modify_the_input_frame():
    df = pd.DataFrame([movie(overview=None)])
    clean_movie_data(df)
    assert len(df) == 1


def test_embedding_text_combines_metadata_and_fills_gaps():
    row = pd.Series(movie(director=None, genres=""))
    text = prepare_text_for_embedding(row)
    assert text == "Title: Movie. Genres: Unknown. Director: Unknown. Overview: A plot."
