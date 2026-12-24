import pytest

from search_engine.text_processor import tokenize


@pytest.mark.parametrize(
    "text, expected",
    [
        ("PYTHON Java", ["python", "java"]),

        ("Hello, world!", ["hello", "world"]),

        (
            "Python and Java are languages",
            ["python", "java", "languages"]
        ),

        ("Python 3.13", ["python", "3", "13"]),

        ("Python python", ["python", "python"]),

        ("", []),

        ("the is a", [])
    ]
)
def test_tokenize(text, expected):

    assert tokenize(text) == expected