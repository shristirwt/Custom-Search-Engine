
# Custom Search Engine

A domain-specific web search engine built from scratch using Python and FastAPI. It crawls websites, constructs an inverted index, processes Boolean queries, and ranks relevant documents using TF-IDF.

The project implements fundamental information retrieval algorithms without relying on external search engine services.

## Features

- Breadth-First Search (BFS) web crawling
- Robots.txt verification and configurable crawl delays
- URL normalization and duplicate detection
- HTML content extraction
- Tokenization and stopword removal
- Inverted indexing with term frequencies
- Boolean search supporting AND/OR precedence
- TF-IDF relevance ranking
- Query-relevant snippet generation
- Persistent JSON-based storage
- In-memory index caching and precomputation
- Configurable search result limits
- REST API with validation and error handling
- Responsive web-based search interface
- 66 passing automated tests

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core search engine |
| FastAPI | REST API |
| Uvicorn | ASGI server |
| Requests | Web crawling |
| BeautifulSoup | HTML parsing |
| NLTK | Text preprocessing |
| JSON | Persistent storage |
| HTML, CSS, JavaScript | Frontend |
| Pytest | Automated testing |

## System Architecture

```mermaid
flowchart TD
    A[Seed URL] --> B[BFS Web Crawler]
    B --> C[HTML Content Extraction]
    C --> D[Text Preprocessing]
    C --> E[Document Storage]
    D --> F[Inverted Index]
    F --> G[Index Storage]
    E --> H[In-Memory Cache]
    G --> H

    I[Search Interface] --> J[FastAPI]
    J --> K[Query Parser]
    K --> L[Boolean Retrieval]
    H --> L
    L --> M[TF-IDF Ranking]
    H --> M
    M --> N[Snippet Generation]
    N --> O[Ranked Search Results]
    O --> I
```

## Project Structure

```text
Custom-Search-Engine/
├── search_engine/
│   ├── __init__.py
│   ├── crawler.py
│   ├── indexer.py
│   ├── query_parser.py
│   ├── ranker.py
│   ├── search.py
│   ├── storage.py
│   └── text_processor.py
├── frontend/
│   ├── index.html
│   ├── CSS stylesheet
│   └── app.js
├── data/                      # Generated at runtime
│   ├── documents.json
│   └── index.json
├── tests/
│   ├── test_text_processor.py
│   ├── test_query_parser.py
│   ├── test_indexer.py
│   ├── test_ranker.py
│   ├── test_crawler.py
│   └── test_api.py
├── docs/
│   └── search-demo.png
├── build_index.py
├── main.py
├── requirements.txt
├── requirements-dev.txt
├── .gitignore
└── README.md
```

## Installation and Setup

The project was developed and tested using Python 3.13.

### 1. Clone the repository

```bash
git clone https://github.com/shristirwt/Custom-Search-Engine.git
cd Custom-Search-Engine
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Activate on Linux or macOS:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Download NLTK stopwords

```bash
python -m nltk.downloader stopwords
```

### 5. Build the search index

Choose a website where crawling is permitted.

```bash
python build_index.py --url https://example.com --max-pages 5 --delay 1
```

| Argument | Description | Default |
|---|---|---|
| `--url` | Starting URL | Required |
| `--max-pages` | Maximum queued page URLs to attempt | 60 |
| `--delay` | Minimum request delay in seconds | 1.0 |

The crawler generates:

- `data/documents.json`: Crawled documents and metadata.
- `data/index.json`: Inverted index containing term frequencies.

The data directory is excluded from version control and generated automatically during successful index construction.

### 6. Start the application

From the project root:

```bash
uvicorn main:app --reload
```

Search interface:

http://127.0.0.1:8000/ui

Interactive API documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application status |
| GET | `/search` | Retrieve ranked search results |
| GET | `/ui` | Search interface |

### Search API

Example request:

```text
GET /search?q=python&limit=5
```

| Parameter | Type | Description |
|---|---|---|
| `q` | String | Required search query, 1–100 characters |
| `limit` | Integer | Maximum returned results, 1–100 (default: 10) |

The response contains the original query, total matching documents, number of returned results, and ranked result objects containing titles, URLs, snippets and TF-IDF scores.

### HTTP Status Codes

| Status | Description |
|---|---|
| 200 | Successful search |
| 400 | Invalid Boolean query |
| 422 | Invalid request parameters |
| 503 | Missing or invalid search index |

## Supported Search Queries

| Query | Behaviour |
|---|---|
| `python` | Single-term search |
| `python machine` | Implicit AND |
| `python AND machine` | Both terms must match |
| `python OR java` | Either term can match |
| `python AND machine OR java` | AND takes precedence over OR |

Parentheses and the NOT operator are not supported.

## Ranking Algorithm

The search engine uses Term Frequency–Inverse Document Frequency (TF-IDF) to calculate document relevance.

```text
TF = Term frequency / Total indexed terms in the document

IDF = ln((Total documents + 1) / (Document frequency + 1)) + 1

TF-IDF = TF × IDF
```

Document scores are calculated by summing the TF-IDF contributions of matching query terms. Results are sorted in descending order of relevance.

Document lengths are precomputed, and only documents satisfying the Boolean query are scored.

## Performance Optimizations

- In-memory caching of documents and the inverted index.
- Precomputation of document lengths from term frequencies.
- Candidate filtering before relevance scoring.
- Configurable result limits.
- HTTP connection reuse through request sessions.

## Automated Testing

Install development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run the complete test suite:

```bash
python -m pytest tests/ -v
```

| Test Module | Test Cases |
|---|---:|
| Text preprocessing | 7 |
| Query parsing | 15 |
| Inverted indexing | 8 |
| TF-IDF ranking | 6 |
| Web crawling | 8 |
| API and static files | 22 |
| **Total** | **66** |

All 66 tests passed during local development.

Crawler tests use simulated HTTP responses, while API tests use isolated temporary index files to avoid modifying actual search data.

## Demonstration

![Custom Search Engine Interface](docs/search-demo.png)

## Design Decisions and Limitations

- Crawling is restricted to the starting URL's origin.
- A maximum of 100 queued page URLs can be attempted per crawl.
- Crawling is single-threaded.
- Search uses lexical matching rather than semantic search.
- JSON-based storage is suitable for small document collections.
- The API must be restarted after rebuilding the index to refresh its cached data.
- The project is designed for domain-specific search rather than web-scale indexing.

## Core Concepts Demonstrated

- Breadth-First Search
- Hash maps, queues and sets
- Inverted indexes and posting lists
- Information retrieval
- Natural language preprocessing
- Boolean retrieval
- TF-IDF relevance ranking
- In-memory caching
- REST API development
- Modular software architecture
- Unit and integration testing