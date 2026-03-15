"""
Sports Team Recruitment Portal
================================
Main entry point – creates the FastAPI application and handles
GraphQL queries and the GraphiQL interface.

Fixed TypeError by using add_route to properly handle the 
GraphQLApp ASGI interface and the custom UI handler.
"""

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from starlette_graphene3 import GraphQLApp
from .schema import schema
from .config import APP_HOST, APP_PORT

# Create the FastAPI application
app = FastAPI(
    title="Sports Team Recruitment Portal",
    description="GraphQL API for recruiting students into sports teams",
    version="1.0.0",
)

# Initialize the Starlette GraphQLApp handler
graphql_handler = GraphQLApp(schema=schema)

# Custom GraphiQL HTML template
GRAPHIQL_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8" />
  <title>Sports Recruitment - GraphQL Playground</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/graphiql/graphiql.min.css" />
  <style>
    body { height: 100vh; margin: 0; overflow: hidden; }
    #graphiql { height: 100vh; }
  </style>
</head>
<body>
  <div id="graphiql">Loading Playground...</div>
  <script src="https://cdn.jsdelivr.net/npm/react/umd/react.production.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/react-dom/umd/react-dom.production.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/graphiql/graphiql.min.js"></script>
  <script>
    // Standardized fetcher
    const fetcher = GraphiQL.createFetcher({ url: '/graphql' });
    
    ReactDOM.render(
      React.createElement(GraphiQL, { 
        fetcher: fetcher,
        headerEditorEnabled: true,
        shouldPersistHeaders: true,
      }),
      document.getElementById('graphiql'),
    );
  </script>
</body>
</html>
"""

async def graphql_ui(request: Request):
    """Serves the custom GraphiQL UI."""
    return HTMLResponse(content=GRAPHIQL_TEMPLATE)

# Standardize routes: GET for UI, POST for API
# Using add_route ensures compatibility with the ASGI graphql_handler
app.add_route("/graphql", graphql_ui, methods=["GET"])
app.add_route("/graphql", graphql_handler, methods=["POST"])

# Also support trailing slash
app.add_route("/graphql/", graphql_ui, methods=["GET"])
app.add_route("/graphql/", graphql_handler, methods=["POST"])


@app.get("/")
def root():
    """Simple health-check / welcome endpoint."""
    return {
        "message": "Sports Team Recruitment Portal",
        "graphql_endpoint": "/graphql",
        "docs": "Access GraphQL Playground at /graphql",
    }


# Run the server when executed directly
if __name__ == "__main__":
    # Standardize display to 127.0.0.1 for local users
    display_host = "127.0.0.1" if APP_HOST == "0.0.0.0" else APP_HOST
    
    print("🏀 Starting Sports Team Recruitment Portal...")
    print(f"   Local Access: http://{display_host}:{APP_PORT}/graphql")
    print(f"   External Access: http://{APP_HOST}:{APP_PORT}/graphql")
    
    uvicorn.run(app, host=APP_HOST, port=APP_PORT)
