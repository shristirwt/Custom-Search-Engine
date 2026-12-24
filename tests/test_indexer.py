import pytest

from search_engine.indexer import InvertedIndex
from search_engine.query_parser import parse_query


@pytest.fixture
def index():

    index = InvertedIndex()

    index.add_document(1, "python python machine learning")
    index.add_document(2, "python programming")
    index.add_document(3, "java programming")

    return index


def test_term_frequencies(index):

    assert index.search("python") == {1: 2, 2: 1}


def test_missing_term(index):

    assert index.search("nonexistent") == {}


@pytest.mark.parametrize(
    "query, expected",
    [
        ("python", {1, 2}),

        ("python AND machine", {1}),

        ("python OR java", {1, 2, 3}),

        ("python AND machine OR java", {1, 3}),

        ("nonexistent", set()),

        ("", set())
    ]
)
def test_search_query(index, query, expected):

    result = index.search_query(parse_query(query))

    assert result == expected