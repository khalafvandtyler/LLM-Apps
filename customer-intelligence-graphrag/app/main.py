from fastapi import FastAPI, HTTPException

from pydantic import BaseModel, Field

from app.ingestion import load_all_data

from app.analytics import (
    customer_metrics,
    customer_segments,
    top_products
)

from app.service import answer_question


app = FastAPI(
    title="Customer Intelligence GraphRAG",
    version="1.0.0"
)


class AskRequest(BaseModel):

    question: str = Field(
        min_length=3,
        max_length=2000
    )

    customer_id: str | None = None


@app.get("/health")
def health():

    return {
        "status": "ok"
    }


@app.get("/customers/{customer_id}/metrics")
def metrics(customer_id: str):

    result = customer_metrics(
        load_all_data(),
        customer_id
    )

    if result is None:

        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return result


@app.get("/analytics/segments")
def segments():

    return customer_segments(
        load_all_data()
    )


@app.get("/analytics/top-products")
def products(limit: int = 10):

    return top_products(
        load_all_data(),
        max(1, min(limit, 50))
    )


@app.post("/ask")
def ask(request: AskRequest):

    try:

        result = answer_question(
            request.question,
            request.customer_id
        )

        if "error" in result:

            raise HTTPException(
                status_code=404,
                detail=result["error"]
            )

        return result

    except HTTPException:

        raise

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=str(exc)
        )