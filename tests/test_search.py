import pytest

from src import search


class FakeCursor:
    def __init__(self, results):
        self.results = results  # list of (columns, rows), one per execute
        self.executed = []
        self.description = None
        self._rows = []

    def execute(self, sql, params):
        self.executed.append((sql, params))
        cols, rows = self.results.pop(0)
        self.description = [(c,) for c in cols]
        self._rows = rows

    def fetchall(self):
        return self._rows

    def close(self):
        pass


class FakeConn:
    def __init__(self, *results):
        self.cur = FakeCursor(list(results))
        self.closed = False

    def cursor(self):
        return self.cur

    def close(self):
        self.closed = True


class FakeModel:
    def __init__(self):
        self.queries = []

    def embed_query(self, text):
        self.queries.append(text)
        return [0.5, -0.25, 1.0]


RESULT_COLS = ["id", "title", "genres", "director", "overview", "distance"]


def test_to_pgvector_formats_a_vector_literal():
    assert search.to_pgvector([1, 0.5, -2]) == "[1.0,0.5,-2.0]"


def test_search_embeds_the_query_and_orders_by_cosine_distance():
    conn = FakeConn((RESULT_COLS, [(1, "Iron Man", "Action", "Jon Favreau", "...", 0.12)]))
    model = FakeModel()

    rows = search.search_movies("billionaire builds a suit", k=3, model=model, conn=conn)

    assert model.queries == ["billionaire builds a suit"]
    sql, params = conn.cur.executed[0]
    assert "vector <=> %s::vector" in sql and "ORDER BY distance LIMIT %s" in sql
    assert params == ["[0.5,-0.25,1.0]", 3]
    assert rows == [dict(zip(RESULT_COLS, (1, "Iron Man", "Action", "Jon Favreau", "...", 0.12)))]
    assert not conn.closed  # caller-owned connections are left open


def test_similar_reuses_the_stored_vector_and_excludes_the_movie_itself():
    conn = FakeConn(
        (["id", "title", "vector"], [(42, "Iron Man", "[0.1,0.2,0.3]")]),
        (RESULT_COLS, [(7, "Iron Man 2", "Action", "Jon Favreau", "...", 0.05)]),
    )
    model = FakeModel()

    matched, rows = search.similar_movies("iron man", k=5, model=model, conn=conn)

    assert matched == "Iron Man"
    assert model.queries == []  # no embedding call needed
    lookup_sql, lookup_params = conn.cur.executed[0]
    assert "ILIKE %s" in lookup_sql and lookup_params == ["iron man"]
    sql, params = conn.cur.executed[1]
    assert "WHERE id <> %s" in sql
    assert params == ["[0.1,0.2,0.3]", 42, 5]
    assert rows[0]["title"] == "Iron Man 2"


def test_similar_falls_back_to_text_search_for_unknown_titles():
    conn = FakeConn((["id", "title", "vector"], []), (RESULT_COLS, []))
    model = FakeModel()

    matched, rows = search.similar_movies("Unknown Film", model=model, conn=conn)

    assert matched is None and rows == []
    assert model.queries == ["Unknown Film"]


def test_user_input_is_always_passed_as_a_parameter():
    conn = FakeConn((["id", "title", "vector"], []), (RESULT_COLS, []))
    search.similar_movies("x'; DROP TABLE movies; --", model=FakeModel(), conn=conn)
    for sql, _ in conn.cur.executed:
        assert "DROP" not in sql


@pytest.mark.parametrize("bad", ["", "   "])
def test_empty_queries_are_rejected(bad):
    with pytest.raises(ValueError):
        search.search_movies(bad, model=FakeModel(), conn=FakeConn())


def test_k_must_be_positive():
    with pytest.raises(ValueError):
        search.nearest_movies([0.1], k=0, conn=FakeConn())
