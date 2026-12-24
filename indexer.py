from collections import defaultdict
from text_processor import tokenize


class InvertedIndex:
    
    def __init__(self):
        self.index = defaultdict(dict)
        
        
    def add_document(self, doc_id, text):
        words = tokenize(text)
        
        for word in words:
            if doc_id not in self.index[word]:
                self.index[word][doc_id] = 0
            
            self.index[word][doc_id] += 1
            
    
    def search(self, word):
        return self.index.get(word, {})
    

    def search_query(self, query):
        operator = query["operator"]
        terms = query["terms"]
        
        if not terms:
            return set()
        
        results = set(self.search(terms[0]).keys())
        
        for term in terms[1:]:
            documents = set(self.search(term).keys())
            
            if operator == "AND":
                results = results & documents
                
            elif operator == "OR":
                results = results | documents
                
        return results 
    
    
