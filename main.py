import logging

from fastapi import FastAPI, Query, HTTPException
from search import search, SearchIndexError


app = FastAPI(title="Custom Search Engine")

logger = logging.getLogger(__name__)


@app.get("/")
def home():
    return {
        "message": "Custom Search Engine API is running"
    }


@app.get("/search")
def search_endpoint(
    q: str = Query(..., min_length=1, max_length=100),
    limit: int = Query(10, ge=1, le=100)
):

    try:
        results = search(q)

        limited_results = results[:limit]

        return {
            "query": q,
            "total_results": len(results),
            "returned_results": len(limited_results),
            "results": limited_results
        }

    except SearchIndexError as e:
        logger.warning("Search index error: %s", e)

        raise HTTPException(
            status_code=503,
            detail="Search index unavailable. Build the index first."
        ) from e

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        ) from e