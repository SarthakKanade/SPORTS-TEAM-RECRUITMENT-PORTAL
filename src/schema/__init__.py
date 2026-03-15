"""
GraphQL Schema Assembly
-----------------------
Combines the root Query and Mutation classes into the final
Graphene schema that the app exposes at /graphql.
"""

import graphene
from .queries import Query
from .mutations import Mutation

# This is the single schema object used by the application
schema = graphene.Schema(query=Query, mutation=Mutation)
