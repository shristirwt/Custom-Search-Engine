import math 

def calculate_tf(term_frequency, total_terms):
    if total_terms == 0:
        return 0
    
    return term_frequency/total_terms


def calculate_idf(total_documents, document_frequency):
    if document_frequency == 0:
        return 0
    
    return math.log((total_documents+1)/(document_frequency+1))+1


def calculate_tfidf(term_frequency, total_terms, total_documents, document_frequency):
    tf = calculate_tf(term_frequency, total_terms)
    idf = calculate_idf(total_documents, document_frequency)
    
    return tf * idf


def rank_documents(
    index,
    documents,
    query_terms,
    document_lengths=None,
    matching_docs=None
):
    if document_lengths is None:
        document_lengths = calculate_document_lengths(index)

    scores = {}
    total_documents = len(documents)

    for term in query_terms:

        postings = index.search(term)
        document_frequency = len(postings)

        idf = calculate_idf(
            total_documents,
            document_frequency
        )

        for doc_id, term_frequency in postings.items():

            if matching_docs is not None:
                if doc_id not in matching_docs:
                    continue

            total_terms = document_lengths.get(doc_id, 0)

            tf = calculate_tf(
                term_frequency,
                total_terms
            )

            score = tf * idf

            scores[doc_id] = scores.get(doc_id, 0) + score

    return sorted(
        scores.items(),
        key=lambda item: item[1],
        reverse=True
    )


def calculate_document_lengths(index):
    document_lengths = {}

    for postings in index.index.values():
        for doc_id, frequency in postings.items():

            document_lengths[doc_id] = (
                document_lengths.get(doc_id, 0) + frequency
            )

    return document_lengths


if __name__ == "__main__":
    from .crawler import crawl
    from .indexer import InvertedIndex

    documents = crawl("https://openai.com", max_pages=5)

    index = InvertedIndex()

    for doc_id, document in documents.items():
        index.add_document(doc_id, document["text"])

    scores = rank_documents(
        index,
        documents,
        ["openai"]
    )

    print("\nTF-IDF Scores:")

    for doc_id, score in scores:
        print(doc_id, score)