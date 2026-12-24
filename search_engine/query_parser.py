from .text_processor import tokenize


def parse_query(query):
    words = query.split()

    if (
        "(" in query
        or ")" in query
        or any(word.upper() == "NOT" for word in words)
    ):
        raise ValueError(
            "Parentheses and NOT operators are not supported"
    )
    
    if not words:
        return {"groups": [], "terms": []}

    groups = [[]]
    expecting_term = True

    for word in words:
        operator = word.upper()

        if operator in ("AND", "OR"):

            if expecting_term:
                raise ValueError("Invalid Boolean query")

            if operator == "OR":
                groups.append([])

            expecting_term = True

        else:
            groups[-1].extend(tokenize(word))
            expecting_term = False

    if expecting_term:
        raise ValueError("Query cannot end with an operator")

    groups = [group for group in groups if group]

    terms = list(dict.fromkeys(
        term for group in groups for term in group
    ))

    return {
        "groups": groups,
        "terms": terms
    }


if __name__ == "__main__":
    print(parse_query("python AND machine"))
    print(parse_query("python OR java"))
    print(parse_query("python machine OR java"))