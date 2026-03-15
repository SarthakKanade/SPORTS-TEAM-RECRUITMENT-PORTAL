# 🏀 Sports Team Recruitment Portal

A GraphQL API for recruiting students into college sports teams. Built with **Python**, **Graphene**, **Neo4j**, and **FastAPI**.

---

## Overview

This project manages the complete tryout-to-roster pipeline:
- Students apply for sports team tryouts
- Coaches track tryout performance
- Status updates (applied → selected / rejected) with max player enforcement
- Final rosters are generated from selected students

## Tech Stack

| Component    | Technology               |
|-------------|--------------------------|
| Language    | Python 3.12              |
| GraphQL     | Graphene 3               |
| Web Server  | FastAPI + Uvicorn        |
| Database    | Neo4j (Graph Database)   |
| DB Driver   | neo4j Python driver      |
| GraphQL IDE | GraphiQL (built-in)      |

## Project Structure

```
├── src/
│   ├── app.py              # FastAPI entry point
│   ├── config.py            # Environment configuration
│   ├── db.py                # Neo4j connection helper
│   ├── seed_data.py         # Sample data seeder
│   ├── services.py          # Business logic & validations
│   └── schema/
│       ├── __init__.py      # Schema assembly
│       ├── types.py         # GraphQL object types
│       ├── queries.py       # Query resolvers
│       └── mutations.py     # Mutation resolvers
├── docs/                    # Documentation
├── test_http.py             # HTTP test script
├── pyproject.toml           # Dependencies (uv)
└── README.md
```

## Prerequisites

- **Python 3.12+**
- **Neo4j** (Community or Desktop Edition)
  - Download from: https://neo4j.com/download/
  - Or use Neo4j Aura (free cloud tier)
- **uv** (Python package manager)
  - Install: `curl -LsSf https://astral.sh/uv/install.sh | sh`

## Setup Instructions

### 1. Start Neo4j

Make sure your Neo4j database is running. Default credentials:
- URI: `bolt://localhost:7687`
- Username: `neo4j`
- Password: `password`

You can change these in a `.env` file:

```env
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password
```

### 2. Install Dependencies

```bash
cd GraphQL_Project
uv sync
```

### 3. Seed Sample Data

```bash
uv run python -m src.seed_data
```

This inserts sample students, sports, teams, tryouts, and a performance record.

### 4. Start the Server

```bash
uv run python -m src.app
```

The server starts at `http://localhost:8000`. Open `http://localhost:8000/graphql` for the GraphiQL playground.

## Sample Queries

### List all teams with their sport

```graphql
query {
  teams {
    id
    coachName
    maxPlayers
    sport {
      name
      category
    }
  }
}
```

### Apply for a tryout

```graphql
mutation {
  applyTryout(input: { studentId: 4, teamId: 1 }) {
    id
    status
  }
}
```

### Update tryout status

```graphql
mutation {
  updateTryoutStatus(input: { tryoutId: 2, status: "selected" }) {
    id
    status
  }
}
```

### Get team roster

```graphql
query {
  teamRoster(teamId: 1) {
    name
    email
  }
}
```

### Add performance

```graphql
mutation {
  addPerformance(input: { tryoutId: 2, score: 88.5, remarks: "Great shooter" }) {
    id
    score
    remarks
  }
}
```

## Running Tests

Make sure the server is running, then:

```bash
uv run python test_http.py
```

## Key Validations

1. Student must exist before applying
2. Team must exist before applying
3. No duplicate tryout applications
4. Status restricted to: `applied`, `selected`, `rejected`
5. Sport category restricted to: `indoor`, `outdoor`
6. Max player limit enforced on selection
7. Performance only for existing tryouts
8. One performance per tryout

## Neo4j Graph Model

```
(:Student)-[:HAS_TRYOUT]->(:Tryout)-[:FOR_TEAM]->(:Team)-[:FOR_SPORT]->(:Sport)
(:Tryout)-[:HAS_PERFORMANCE]->(:Performance)
```

See [docs/neo4j_model.md](docs/neo4j_model.md) for detailed Cypher examples.

## Visualizing Data in Neo4j Aura

Since you are using Neo4j Aura, you can visualize your graph data directly in the cloud console:

1.  Log in to your [Neo4j Aura Console](https://console.neo4j.io/).
2.  Find your instance named **"Sports"**.
3.  Click on the **"Query"** button or **"Explore"** button.
4.  In the Query tab, run `MATCH (n) RETURN n` to see all nodes and relationships.
5.  You can also use the sample Cypher queries in [docs/neo4j_model.md](docs/neo4j_model.md).

---

*Built for college assignment – Sports Team Recruitment using GraphQL and Neo4j.*
