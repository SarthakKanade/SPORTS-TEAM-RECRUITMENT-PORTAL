"""
Configuration
-------------
Loads environment variables for Neo4j connection and app settings.
Uses python-dotenv so you can put values in a .env file during development.
"""

import os
from dotenv import load_dotenv

# Load .env file if it exists (handy for local dev)
load_dotenv()

# ── Neo4j connection settings ──────────────────────────────────────
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

# ── App settings ───────────────────────────────────────────────────
APP_HOST = os.getenv("APP_HOST", "0.0.0.0")
APP_PORT = int(os.getenv("APP_PORT", "8000"))
