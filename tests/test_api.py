import pytest

from pathlib import Path
from fastapi.testclient import TestClient

from main import app
from search_engine.indexer import InvertedIndex
from search_engine.storage import (
    save_data,
    DATA_DIR,
    DOCUMENTS_FILE,
    INDEX_FILE
)
from search_engine.search import load_search_data


@pytest.fixture
def client(tmp_path, monkeypatch):

    monkeypatch.chdir(tmp_path)

    documents = {
        1: {
            "title": "Python Tutorial",
            "url": "https://example.test/python",
            "text": "python python machine learning"
        },

        2: {
            "title": "Python Programming",
            "url": "https://example.test/programming",
            "text": "python programming basics"
        },

        3: {
            "title": "Java Tutorial",
            "url": "https://example.test/java",
            "text": "java programming"
        }
    }

    index = InvertedIndex()

    for doc_id, document in documents.items():

        index.add_document(
            doc_id,
            document["text"]
        )

    DATA_DIR.mkdir(exist_ok=True)

    save_data(documents, DOCUMENTS_FILE)
    save_data(dict(index.index), INDEX_FILE)

    load_search_data.cache_clear()

    try:

        with TestClient(app) as test_client:

            yield test_client

    finally:

        load_search_data.cache_clear()
        
        
def test_home(client):

    response = client.get("/")

    assert response.status_code == 200

    assert response.json()["message"] == (
        "Custom Search Engine API is running"
    )


def test_search_ranked_results(client):

    response = client.get(
        "/search",
        params={"q": "python"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_results"] == 2
    assert data["returned_results"] == 2

    first_result = data["results"][0]

    assert first_result["title"] == "Python Tutorial"

    assert first_result["url"] == (
        "https://example.test/python"
    )

    assert "python" in first_result["snippet"].lower()

    assert first_result["score"] >= data["results"][1]["score"]


@pytest.mark.parametrize(
    "query, expected_count",
    [
        ("python AND machine", 1),
        ("python OR java", 3),
        ("python AND machine OR java", 2)
    ]
)
def test_boolean_search(client, query, expected_count):

    response = client.get(
        "/search",
        params={"q": query}
    )

    assert response.status_code == 200

    assert response.json()["total_results"] == expected_count


def test_no_results(client):

    response = client.get(
        "/search",
        params={"q": "nonexistent"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_results"] == 0
    assert data["results"] == []


def test_result_limit(client):

    response = client.get(
        "/search",
        params={
            "q": "python",
            "limit": 1
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_results"] == 2
    assert data["returned_results"] == 1
    assert len(data["results"]) == 1
    
    
@pytest.mark.parametrize(
    "query",
    [
        "python AND",
        "python NOT java",
        "(python OR java)",
        "   "
    ]
)
def test_invalid_query(client, query):

    response = client.get(
        "/search",
        params={"q": query}
    )

    assert response.status_code == 400


@pytest.mark.parametrize(
    "params",
    [
        {},
        {"q": ""},
        {"q": "p" * 101},
        {"q": "python", "limit": 0},
        {"q": "python", "limit": 101},
        {"q": "python", "limit": "abc"}
    ]
)
def test_invalid_parameters(client, params):

    response = client.get(
        "/search",
        params=params
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "state",
    ["missing", "corrupted"]
)
def test_index_unavailable(client, state):

    index_file = INDEX_FILE

    if state == "missing":

        index_file.unlink()

    else:

        index_file.write_text(
            "invalid JSON",
            encoding="utf-8"
        )

    load_search_data.cache_clear()

    response = client.get(
        "/search",
        params={"q": "python"}
    )

    assert response.status_code == 503

    assert response.json()["detail"] == (
        "Search index unavailable. Build the index first."
    )
    
    
def test_search_interface(client):

    response = client.get("/ui")

    assert response.status_code == 200

    assert "Custom Search Engine" in response.text

    assert "search-form" in response.text


@pytest.mark.parametrize(
    "filename, expected_content",
    [
        ("style.css", ".search-section"),
        ("app.js", "searchForm")
    ]
)
def test_static_files(client, filename, expected_content):

    response = client.get(f"/static/{filename}")

    assert response.status_code == 200

    assert expected_content in response.text