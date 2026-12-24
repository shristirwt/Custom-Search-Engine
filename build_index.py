from crawler import crawl
from indexer import InvertedIndex
from storage import save_data


if __name__ == "__main__":
    start_url = "https://openai.com"
    
    documents = crawl(start_url, max_pages=60)
    
    index = InvertedIndex()
    
    for doc_id, document in documents.items():
        index.add_document(doc_id, document["text"])
        
    print("\nIndex statistics")
    print(f"Documents indexed: {len(documents)}")
    print(f"Unique terms: {len(index.index)}")
        
    save_data(documents, "documents.json")
    save_data(dict(index.index), "index.json")
        
    print("\nIndex built and saved successfully")