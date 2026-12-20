from app.ingestion import (
    load_all_data,
    validate_references
)

from app.graph import CustomerGraph


def main():

    data = load_all_data()

    validate_references(data)

    graph = CustomerGraph()

    try:

        graph.driver.verify_connectivity()

        graph.setup_constraints()

        graph.ingest(data)

        graph.create_vector_indexes()

        graph.create_embeddings(data)

        print("Graph created successfully!")

    finally:

        graph.close()


if __name__ == "__main__":

    main()