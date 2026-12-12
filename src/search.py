"""Semantic search over the movies table using pgvector cosine distance."""
from .config import TABLE_NAME

_COLUMNS = "title, genres, director, overview"


def to_pgvector(vector) -> str:
    """Formats an embedding as a pgvector literal, e.g. '[0.1,0.2]'."""
    return "[" + ",".join(repr(float(x)) for x in vector) + "]"


def _rows_to_dicts(cur):
    names = [d[0] for d in cur.description]
    return [dict(zip(names, row)) for row in cur.fetchall()]


def nearest_movies(vector, k=10, conn=None, exclude_id=None):
    """Returns the k movies closest to `vector`, best match first."""
    if k < 1:
        raise ValueError("k must be at least 1")
    sql = f"SELECT id, {_COLUMNS}, vector <=> %s::vector AS distance FROM {TABLE_NAME}"
    params = [to_pgvector(vector)]
    if exclude_id is not None:
        sql += " WHERE id <> %s"
        params.append(exclude_id)
    sql += " ORDER BY distance LIMIT %s"
    params.append(k)
    return _query(sql, params, conn)


def search_movies(query: str, k=10, model=None, conn=None):
    """Free-text search: embeds the query, then finds the nearest movies."""
    if not query or not query.strip():
        raise ValueError("query must not be empty")
    if model is None:
        from .embedding import get_embeddings_model
        model = get_embeddings_model()
    return nearest_movies(model.embed_query(query), k=k, conn=conn)


def similar_movies(title: str, k=5, model=None, conn=None):
    """Movies similar to a given title.

    Reuses the stored vector of the best title match, so no embedding call is needed when the
    movie is in the table, and excludes that movie from its own results.
    """
    rows = _query(
        f"SELECT id, title, vector::text AS vector FROM {TABLE_NAME} "
        "WHERE title ILIKE %s ORDER BY imdb_votes DESC NULLS LAST LIMIT 1",
        [title], conn)
    if not rows:
        return None, search_movies(title, k=k, model=model, conn=conn)
    target = rows[0]
    vector = [float(x) for x in target["vector"].strip("[]").split(",")]
    return target["title"], nearest_movies(vector, k=k, conn=conn, exclude_id=target["id"])


def _query(sql, params, conn):
    owns_conn = conn is None
    if owns_conn:
        from .database import get_connection
        conn = get_connection()
    try:
        cur = conn.cursor()
        try:
            cur.execute(sql, params)
            return _rows_to_dicts(cur)
        finally:
            cur.close()
    finally:
        if owns_conn:
            conn.close()
