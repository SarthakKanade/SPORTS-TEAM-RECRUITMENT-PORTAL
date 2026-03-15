"""
Database Helper
---------------
Provides a lightweight wrapper around the Neo4j Python driver.
All Cypher queries in the project go through the `run_query` function.
"""

import os
import certifi
from neo4j import GraphDatabase
from .config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD

# Ensure SSL certificates are found (common issue on macOS/Aura)
os.environ['SSL_CERT_FILE'] = certifi.where()

# Create a single driver instance (connection pool) for the application
_driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))


def get_driver():
    """Return the shared Neo4j driver instance."""
    return _driver


def run_query(cypher, parameters=None, single=False):
    """
    Execute a Cypher query and return the results.

    Args:
        cypher:     The Cypher query string.
        parameters: Optional dict of query parameters.
        single:     If True, return only the first record (or None).

    Returns:
        A list of Record objects, or a single Record if `single=True`.
    """
    with _driver.session() as session:
        result = session.run(cypher, parameters or {})
        records = [record.data() for record in result]

    if single:
        return records[0] if records else None
    return records


def close_driver():
    """Close the Neo4j driver – call this when the app shuts down."""
    _driver.close()
