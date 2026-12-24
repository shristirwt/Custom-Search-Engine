from indexer import InvertedIndex 
from query_parser import parse_query 
from ranker import rank_documents 
from storage import load_data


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


def search(query):
    documents = load_data("documents.json")
    saved_index = load_data("index.json")
    
    index = InvertedIndex()
    index.index.update(saved_index)
    
        
    parsed_query = parse_query(query)
    
    matching_docs = index.search_query(parsed_query)
    
    ranked_results = rank_documents(
        index,
        documents,
        parsed_query["terms"]
    )
    
    ranked_results = [
        (doc_id, score)
        for doc_id, score in ranked_results
        if doc_id in matching_docs
    ]
    
    results = []
    
    for doc_id, score in ranked_results:
        results.append({
            "title": documents[str(doc_id)]["title"],
            "url": documents[str(doc_id)]["url"],
            "snippet": generate_snippet(
                documents[str(doc_id)]["text"],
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