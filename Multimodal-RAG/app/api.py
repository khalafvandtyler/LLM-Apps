
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.retriever import RAGRetriever


app = FastAPI(
    title="Multimodal RAG",
    version="1.0.0"
)


class SearchRequest(BaseModel):

    domain: str

    query: str

    top_k: int = Field(
        default=5,
        ge=1,
        le=50
    )

    expand_relationships: bool = True


@app.get("/health")
def health():

    return {
        "status": "healthy",
        "storage": "local filesystem",
        "database": False
    }


@app.post("/retrieve")
def retrieve(request: SearchRequest):

    try:

        retriever = RAGRetriever(
            request.domain
        )

        results = retriever.retrieve(
            query=request.query,
            top_k=request.top_k,
            expand=request.expand_relationships
        )

        return {
            "domain": request.domain,
            "query": request.query,
            "results": results
        }

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
