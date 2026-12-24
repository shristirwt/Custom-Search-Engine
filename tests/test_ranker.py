import pytest

from search_engine.indexer import InvertedIndex

from search_engine.ranker import (
    calculate_tf,
    calculate_idf,
    calculate_document_lengths,
    rank_documents
)


@pytest.fixture
def search_data():

    documents = {
        1: {"text": "python python java"},
        2: {"text": "python java java java"}
    }

    index = InvertedIndex()

    for doc_id, document in documents.items():

        index.add_document(
            doc_id,
            document["text"]
        )

    return index, documents


def test_calculate_tf():

    assert calculate_tf(2, 4) == 0.5

    assert calculate_tf(0, 0) == 0


def test_calculate_idf():

    assert calculate_idf(2, 2) == 1

    assert calculate_idf(2, 0) == 0

    assert calculate_idf(10, 1) > calculate_idf(10, 5)


def test_document_lengths(search_data):

    index, documents = search_data

    assert calculate_document_lengths(index) == {
        1: 3,
        2: 4
    }


def test_ranking_order(search_data):

    index, documents = search_data

    results = rank_documents(
        index,
        documents,
        ["python"]
    )

    assert results[0][0] == 1

    assert results[0][1] == pytest.approx(2 / 3)

    assert results[1][1] == pytest.approx(1 / 4)


def test_candidate_filtering(search_data):

    index, documents = search_data

    results = rank_documents(
        index,
        documents,
        ["python"],
        matching_docs={2}
    )

    assert len(results) == 1
    assert results[0][0] == 2


def test_no_matching_terms(search_data):

    index, documents = search_data

    assert rank_documents(
        index,
        documents,
        ["nonexistent"]
    ) == []