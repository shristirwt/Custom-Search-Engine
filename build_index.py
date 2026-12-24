import argparse

from search_engine.crawler import crawl
from search_engine.indexer import InvertedIndex
from search_engine.storage import (
    save_data,
    DATA_DIR,
    DOCUMENTS_FILE,
    INDEX_FILE
)


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Build the search engine index"
    )

    parser.add_argument("--url", required=True)
    parser.add_argument("--max-pages", type=int, default=60)
    parser.add_argument("--delay", type=float, default=1.0)

    args = parser.parse_args()

    documents = crawl(
        args.url,
        max_pages=args.max_pages,
        delay=args.delay
    )

    if not documents:
        print("No documents crawled. Index not overwritten.")
        raise SystemExit(1)

    index = InvertedIndex()

    for doc_id, document in documents.items():
        index.add_document(doc_id, document["text"])

    print("\nIndex Statistics")
    print(f"Documents indexed: {len(documents)}")
    print(f"Unique terms: {len(index.index)}")

    DATA_DIR.mkdir(exist_ok=True)

    save_data(documents, DOCUMENTS_FILE)
    save_data(dict(index.index), INDEX_FILE)

    print("\nIndex built and saved successfully")