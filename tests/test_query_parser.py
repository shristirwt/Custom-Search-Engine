import pytest

from search_engine.query_parser import parse_query


@pytest.mark.parametrize(
    "query, expected_groups, expected_terms",
    [
        (
            "python",
            [["python"]],
            ["python"]
        ),

        (
            "python machine",
            [["python", "machine"]],
            ["python", "machine"]
        ),

        (
            "python AND machine",
            [["python", "machine"]],
            ["python", "machine"]
        ),

        (
            "python OR java",
            [["python"], ["java"]],
            ["python", "java"]
        ),

        (
            "python AND machine OR java",
            [["python", "machine"], ["java"]],
            ["python", "machine", "java"]
        ),

        (
            "PYTHON or JAVA",
            [["python"], ["java"]],
            ["python", "java"]
        ),

        (
            "candy OR java",
            [["candy"], ["java"]],
            ["candy", "java"]
        ),

        (
            "python OR python",
            [["python"], ["python"]],
            ["python"]
        ),

        (
            "",
            [],
            []
        ),

        (
            "the",
            [],
            []
        )
    ]
)
def test_valid_queries(
    query,
    expected_groups,
    expected_terms
):

    result = parse_query(query)

    assert result["groups"] == expected_groups
    assert result["terms"] == expected_terms


@pytest.mark.parametrize(
    "query",
    [
        "AND python",
        "python OR",
        "python AND OR java",
        "python NOT java",
        "(python OR java)"
    ]
)
def test_invalid_queries(query):

    with pytest.raises(ValueError):

        parse_query(query)