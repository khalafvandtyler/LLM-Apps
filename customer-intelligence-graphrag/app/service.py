import json

from app.ingestion import load_all_data

from app.analytics import (
    customer_metrics,
    customer_segments,
    top_products
)

from app.graph import CustomerGraph

from app.llm import generate_answer


def answer_question(question, customer_id=None):

    data = load_all_data()

    graph = CustomerGraph()

    try:

        if customer_id:

            graph_context = graph.get_customer_context(
                customer_id
            )

            if graph_context is None:

                return {
                    "error": "Customer not found"
                }

            evidence = {

                "customer_graph": graph_context,

                "customer_metrics": customer_metrics(
                    data,
                    customer_id
                )

            }

        else:

            evidence = {

                "relevant_searches": graph.relevant_searches(
                    question,
                    limit=8
                ),

                "similar_customers": graph.similar_customers(
                    question,
                    limit=5
                ),

                "customer_segments": customer_segments(
                    data
                ),

                "top_products": top_products(data)

            }

        answer = generate_answer(
            question,
            json.dumps(
                evidence,
                indent=2,
                default=str
            )
        )

        return {

            "answer": answer,

            "evidence": evidence

        }

    finally:

        graph.close()