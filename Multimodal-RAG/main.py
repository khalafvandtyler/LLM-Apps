
import argparse
import json

import uvicorn

from app.pipeline import IngestionPipeline
from app.retriever import RAGRetriever


def main():

    parser = argparse.ArgumentParser(
        description="Multimodal Website RAG"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    ingest_parser = subparsers.add_parser(
        "ingest"
    )

    ingest_parser.add_argument(
        "--domain",
        required=True
    )

    query_parser = subparsers.add_parser(
        "query"
    )

    query_parser.add_argument(
        "--domain",
        required=True
    )

    query_parser.add_argument(
        "--text",
        required=True
    )

    query_parser.add_argument(
        "--top-k",
        type=int,
        default=5
    )

    subparsers.add_parser(
        "serve"
    )

    args = parser.parse_args()

    if args.command == "ingest":

        pipeline = IngestionPipeline(
            args.domain
        )

        pipeline.ingest()

    elif args.command == "query":

        retriever = RAGRetriever(
            args.domain
        )

        results = retriever.retrieve(
            query=args.text,
            top_k=args.top_k
        )

        print(
            json.dumps(
                results,
                indent=2,
                ensure_ascii=False
            )
        )

    elif args.command == "serve":

        uvicorn.run(
            "app.api:app",
            host="127.0.0.1",
            port=8000,
            reload=False
        )


if __name__ == "__main__":

    main()
