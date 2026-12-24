import logging
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi import FastAPI, Query, HTTPException
from search_engine.search import search, SearchIndexError


app = FastAPI(title="Custom Search Engine")

BASE_DIR = Path(__file__).resolve().parent

FRONTEND_DIR = BASE_DIR / "frontend"

app.mount(
    "/static",
    StaticFiles(directory=FRONTEND_DIR),
    name="static"
)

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
        
        
@app.get("/ui", include_in_schema=False)
def search_interface():
    return FileResponse(
        FRONTEND_DIR / "index.html"
    )