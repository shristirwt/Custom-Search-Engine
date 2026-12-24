from fastapi import FastAPI, Query
from search import search


app = FastAPI(title = "Custom Search Engine")


@app.get("/")
def home():
    return {"message": "Custom Search Engine API is running"}


@app.get("/search")
def search_endpoint(q: str = Query(..., min_length=1, max_length=100)):
    results = search(q)
    
    return {
        "query": q,
        "total_results": len(results),
        "results": results
    }