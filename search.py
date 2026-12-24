from indexer import InvertedIndex 
from query_parser import parse_query 
from ranker import rank_documents 
from storage import load_data
from functools import lru_cache
from ranker import rank_documents, calculate_document_lengths
import json


class SearchIndexError(Exception):
    pass


def generate_snippet(text, query_terms, snippet_length = 200):
    text_lower = text.lower()
    
    for term in query_terms:
        position = text_lower.find(term.lower())
        
        if position != -1:
            start = max(0, position-80)
            end = min(len(text), position+snippet_length)
            
            if start > 0:
                while start < position and not text[start].isspace():
                    start += 1
                    
            if end < len(text):
                while end < len(text) and not text[end].isspace():
                    end += 1
                    
                    
            snippet = text[start:end].strip()
            
            if start > 0:
                snippet = "..." + snippet
                
            if end < len(text):
                snippet += "..."
                
            return snippet
        
    return text[:snippet_length]


@lru_cache(maxsize=1)
def load_search_data():

    try:
        documents = load_data("documents.json")
        saved_index = load_data("index.json")

    except (OSError, json.JSONDecodeError, UnicodeError) as e:
        raise SearchIndexError(
            "Unable to load search index files"
        ) from e

    if not isinstance(documents, dict) or not documents:
        raise SearchIndexError("Invalid document collection")

    if not isinstance(saved_index, dict):
        raise SearchIndexError("Invalid inverted index")

    for document in documents.values():

        if not isinstance(document, dict):
            raise SearchIndexError("Invalid document format")

        for field in ("title", "url", "text"):
            if not isinstance(document.get(field), str):
                raise SearchIndexError("Invalid document field")

    for postings in saved_index.values():

        if not isinstance(postings, dict):
            raise SearchIndexError("Invalid posting list")

        for doc_id, frequency in postings.items():

            if doc_id not in documents:
                raise SearchIndexError("Unknown document ID")

            if type(frequency) is not int or frequency <= 0:
                raise SearchIndexError("Invalid term frequency")

    index = InvertedIndex()
    index.index.update(saved_index)

    document_lengths = calculate_document_lengths(index)

    print("Search data loaded into memory")

    return documents, index, document_lengths


def search(query):

    if not query.strip():
        raise ValueError("Search query cannot be empty")

    parsed_query = parse_query(query)

    documents, index, document_lengths = load_search_data()

    matching_docs = index.search_query(parsed_query)

    if not matching_docs:
        return []

    ranked_results = rank_documents(
        index,
        documents,
        parsed_query["terms"],
        document_lengths,
        matching_docs
    )

    results = []

    for doc_id, score in ranked_results:

        document = documents[doc_id]

        results.append({
            "title": document["title"],
            "url": document["url"],
            "snippet": generate_snippet(
                document["text"],
                parsed_query["terms"]
            ),
            "score": score
        })

    return results


if __name__ == "__main__":
    results = search("chatgpt")

    print("\nSearch Results:")

    for result in results:
        print(f"Title: {result['title']}")
        print(f"URL: {result['url']}")
        print(f"Snippet: {result['snippet']}")
        print(f"Score: {result['score']}")
        print()