from collections import defaultdict
from .text_processor import tokenize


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
        groups = query["groups"]

        final_results = set()

        for group in groups:
            if not group:
                continue

            group_results = set(
                self.search(group[0]).keys()
            )

            for term in group[1:]:
                documents = set(
                    self.search(term).keys()
                )

                group_results &= documents

            final_results |= group_results

        return final_results
    
    
