from text_processor import tokenize


def parse_query(query):
    query = query.lower()
    
    if "and" in query:
        parts = query.split(" and ")
        operator = "AND"
        
    elif "or" in query:
        parts = query.split(" or ")
        operator = "OR"
        
    else:
        parts = [query]
        operator = "AND"
        
    terms = []
    
    for part in parts:
        terms.extend(tokenize(part))
        
        
    return {
        "operator": operator,
        "terms": terms
    }


if __name__ == "__main__":

    print(parse_query("python AND machine"))
    print(parse_query("python or machine"))
    print(parse_query("python machine learning"))