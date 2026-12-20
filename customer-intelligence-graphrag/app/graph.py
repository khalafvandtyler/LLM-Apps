from neo4j import GraphDatabase

from app.config import (
    NEO4J_URI,
    NEO4J_USERNAME,
    NEO4J_PASSWORD
)

from app.embeddings import (
    embed,
    build_customer_profile
)


class CustomerGraph:

    def __init__(self):

        self.driver = GraphDatabase.driver(
            NEO4J_URI,
            auth=(
                NEO4J_USERNAME,
                NEO4J_PASSWORD
            )
        )

    def close(self):

        self.driver.close()

    def setup_constraints(self):

        queries = [

            "CREATE CONSTRAINT customer_id IF NOT EXISTS "
            "FOR (n:Customer) REQUIRE n.id IS UNIQUE",

            "CREATE CONSTRAINT order_id IF NOT EXISTS "
            "FOR (n:Order) REQUIRE n.id IS UNIQUE",

            "CREATE CONSTRAINT product_id IF NOT EXISTS "
            "FOR (n:Product) REQUIRE n.id IS UNIQUE",

            "CREATE CONSTRAINT payment_id IF NOT EXISTS "
            "FOR (n:Payment) REQUIRE n.id IS UNIQUE",

            "CREATE CONSTRAINT search_id IF NOT EXISTS "
            "FOR (n:Search) REQUIRE n.id IS UNIQUE",

            "CREATE CONSTRAINT review_id IF NOT EXISTS "
            "FOR (n:Review) REQUIRE n.id IS UNIQUE"
        ]

        with self.driver.session() as session:

            for query in queries:
                session.run(query)

    def ingest(self, data):

        with self.driver.session() as session:

            # Customers
            session.run("""
                UNWIND $rows AS x

                MERGE (c:Customer {id:x.id})

                SET c.name = x.name,
                    c.city = x.city,
                    c.customer_type = x.customer_type

            """, rows=data["customers"])

            # Products
            session.run("""
                UNWIND $rows AS x

                MERGE (p:Product {id:x.id})

                SET p.name = x.name,
                    p.category = x.category,
                    p.description = x.description,
                    p.price = x.price

            """, rows=data["products"])

            # Orders
            session.run("""
                UNWIND $rows AS x

                MATCH (c:Customer {id:x.customer_id})

                MERGE (o:Order {id:x.id})

                SET o.total = x.total,
                    o.status = x.status,
                    o.created_at = x.created_at

                MERGE (c)-[:PLACED]->(o)

            """, rows=data["orders"])

            # Order items
            session.run("""
                UNWIND $rows AS x

                MATCH (o:Order {id:x.order_id})
                MATCH (p:Product {id:x.product_id})

                MERGE (o)-[r:CONTAINS]->(p)

                SET r.quantity = x.quantity,
                    r.unit_price = x.unit_price

            """, rows=data["order_items"])

            # Payments
            session.run("""
                UNWIND $rows AS x

                MATCH (o:Order {id:x.order_id})

                MERGE (p:Payment {id:x.id})

                SET p.amount = x.amount,
                    p.status = x.status,
                    p.method = x.method

                MERGE (o)-[:HAS_PAYMENT]->(p)

            """, rows=data["payments"])

            # Searches
            session.run("""
                UNWIND $rows AS x

                MATCH (c:Customer {id:x.customer_id})

                MERGE (s:Search {id:x.id})

                SET s.query = x.query

                MERGE (c)-[:SEARCHED]->(s)

            """, rows=data["searches"])

            # Reviews
            session.run("""
                UNWIND $rows AS x

                MATCH (c:Customer {id:x.customer_id})
                MATCH (p:Product {id:x.product_id})

                MERGE (r:Review {id:x.id})

                SET r.rating = x.rating,
                    r.comment = x.comment

                MERGE (c)-[:WROTE]->(r)
                MERGE (r)-[:REVIEWS]->(p)

            """, rows=data["reviews"])

    def create_vector_indexes(self):

        with self.driver.session() as session:

            session.run("""
                CREATE VECTOR INDEX customer_embedding IF NOT EXISTS

                FOR (c:Customer)
                ON (c.embedding)

                OPTIONS {
                    indexConfig: {
                        `vector.dimensions`: 384,
                        `vector.similarity_function`: 'cosine'
                    }
                }
            """)

            session.run("""
                CREATE VECTOR INDEX search_embedding IF NOT EXISTS

                FOR (s:Search)
                ON (s.embedding)

                OPTIONS {
                    indexConfig: {
                        `vector.dimensions`: 384,
                        `vector.similarity_function`: 'cosine'
                    }
                }
            """)

    def create_embeddings(self, data):

        customer_embeddings = []

        for customer in data["customers"]:

            profile = build_customer_profile(
                customer,
                data
            )

            customer_embeddings.append({

                "id": customer["id"],

                "profile": profile,

                "embedding": embed(profile)

            })

        search_embeddings = [

            {
                "id": s["id"],
                "embedding": embed(s["query"])
            }

            for s in data["searches"]
        ]

        with self.driver.session() as session:

            session.run("""
                UNWIND $rows AS x

                MATCH (c:Customer {id:x.id})

                SET c.profile_text = x.profile,
                    c.embedding = x.embedding

            """, rows=customer_embeddings)

            session.run("""
                UNWIND $rows AS x

                MATCH (s:Search {id:x.id})

                SET s.embedding = x.embedding

            """, rows=search_embeddings)

    def get_customer_context(self, customer_id):

        query = """

        MATCH (c:Customer {id:$customer_id})

        OPTIONAL MATCH (c)-[:PLACED]->(o:Order)

        OPTIONAL MATCH (o)-[r:CONTAINS]->(p:Product)

        OPTIONAL MATCH (o)-[:HAS_PAYMENT]->(pay:Payment)

        WITH c,o,r,p,pay

        OPTIONAL MATCH (c)-[:SEARCHED]->(s:Search)

        RETURN

        c {.* , embedding:null} AS customer,

        collect(DISTINCT {
            order_id:o.id,
            total:o.total,
            status:o.status,
            product:p.name,
            quantity:r.quantity,
            payment_status:pay.status
        }) AS orders,

        collect(DISTINCT s.query) AS searches

        """

        with self.driver.session() as session:

            result = session.run(
                query,
                customer_id=customer_id
            ).single()

            return dict(result) if result else None

    def similar_customers(self, text, limit=5):

        vector = embed(text)

        query = """

        CALL db.index.vector.queryNodes(
            'customer_embedding',
            $limit,
            $vector
        )

        YIELD node, score

        RETURN
            node.id AS customer_id,
            node.name AS name,
            node.city AS city,
            score

        ORDER BY score DESC

        """

        with self.driver.session() as session:

            return [
                dict(r)
                for r in session.run(
                    query,
                    limit=limit,
                    vector=vector
                )
            ]

    def relevant_searches(self, text, limit=10):

        vector = embed(text)

        query = """

        CALL db.index.vector.queryNodes(
            'search_embedding',
            $limit,
            $vector
        )

        YIELD node, score

        MATCH (c:Customer)-[:SEARCHED]->(node)

        RETURN
            c.id AS customer_id,
            c.name AS customer_name,
            node.query AS search_query,
            score

        ORDER BY score DESC

        """

        with self.driver.session() as session:

            return [
                dict(r)
                for r in session.run(
                    query,
                    limit=limit,
                    vector=vector
                )
            ]