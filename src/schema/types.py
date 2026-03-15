"""
GraphQL Object Types
--------------------
Defines the Graphene ObjectTypes that map to our Neo4j node labels.
Nested resolvers allow querying related data through the graph.
"""

import graphene
from ..services import list_teams, list_tryouts, list_performances


# ── Student ────────────────────────────────────────────────────────
class StudentType(graphene.ObjectType):
    id = graphene.Int()
    name = graphene.String()
    email = graphene.String()


# ── Sport ──────────────────────────────────────────────────────────
class SportType(graphene.ObjectType):
    id = graphene.Int()
    name = graphene.String()
    category = graphene.String()


# ── Team ───────────────────────────────────────────────────────────
class TeamType(graphene.ObjectType):
    id = graphene.Int()
    coach_name = graphene.String()
    max_players = graphene.Int()
    sport = graphene.Field(SportType)

    def resolve_sport(self, info):
        """Resolve the sport linked to this team via FOR_SPORT relationship."""
        # If sport data was already loaded (e.g. from list_teams), use it directly
        if isinstance(self, dict):
            data = self
        else:
            data = self.__dict__ if hasattr(self, '__dict__') else {}

        sport_name = data.get("sport_name") or (self.get("sport_name") if isinstance(self, dict) else None)
        if sport_name:
            return SportType(
                id=data.get("sport_id"),
                name=sport_name,
                category=data.get("sport_category"),
            )

        # Fallback: fetch from DB
        from ..db import run_query
        team_id = data.get("id") or (self.get("id") if isinstance(self, dict) else getattr(self, "id", None))
        result = run_query(
            "MATCH (t:Team {id: $id})-[:FOR_SPORT]->(sp:Sport) RETURN sp.id AS id, sp.name AS name, sp.category AS category",
            {"id": team_id},
            single=True,
        )
        if result:
            return SportType(**result)
        return None


# ── Tryout ─────────────────────────────────────────────────────────
class TryoutType(graphene.ObjectType):
    id = graphene.Int()
    status = graphene.String()
    student = graphene.Field(StudentType)
    team = graphene.Field(TeamType)

    def resolve_student(self, info):
        """Resolve the student who applied for this tryout."""
        if isinstance(self, dict):
            data = self
        else:
            data = self.__dict__ if hasattr(self, '__dict__') else {}

        student_name = data.get("student_name") or (self.get("student_name") if isinstance(self, dict) else None)
        if student_name:
            return StudentType(
                id=data.get("student_id"),
                name=student_name,
                email=data.get("student_email"),
            )

        from ..db import run_query
        tryout_id = data.get("id") or (self.get("id") if isinstance(self, dict) else getattr(self, "id", None))
        result = run_query(
            "MATCH (s:Student)-[:HAS_TRYOUT]->(tr:Tryout {id: $id}) RETURN s.id AS id, s.name AS name, s.email AS email",
            {"id": tryout_id},
            single=True,
        )
        if result:
            return StudentType(**result)
        return None

    def resolve_team(self, info):
        """Resolve the team this tryout is for."""
        if isinstance(self, dict):
            data = self
        else:
            data = self.__dict__ if hasattr(self, '__dict__') else {}

        team_id = data.get("team_id")
        if team_id:
            return TeamType(
                id=team_id,
                coach_name=data.get("team_coach_name"),
                max_players=data.get("team_max_players"),
            )

        from ..db import run_query
        tryout_id = data.get("id") or (self.get("id") if isinstance(self, dict) else getattr(self, "id", None))
        result = run_query(
            """
            MATCH (tr:Tryout {id: $id})-[:FOR_TEAM]->(t:Team)-[:FOR_SPORT]->(sp:Sport)
            RETURN t.id AS id, t.coach_name AS coach_name, t.max_players AS max_players,
                   sp.id AS sport_id, sp.name AS sport_name, sp.category AS sport_category
            """,
            {"id": tryout_id},
            single=True,
        )
        if result:
            return TeamType(**result)
        return None


# ── Performance ────────────────────────────────────────────────────
class PerformanceType(graphene.ObjectType):
    id = graphene.Int()
    score = graphene.Float()
    remarks = graphene.String()
    tryout = graphene.Field(TryoutType)

    def resolve_tryout(self, info):
        """Resolve the tryout this performance belongs to."""
        if isinstance(self, dict):
            data = self
        else:
            data = self.__dict__ if hasattr(self, '__dict__') else {}

        tryout_id = data.get("tryout_id")
        if tryout_id:
            return TryoutType(
                id=tryout_id,
                status=data.get("tryout_status"),
            )

        from ..db import run_query
        perf_id = data.get("id") or (self.get("id") if isinstance(self, dict) else getattr(self, "id", None))
        result = run_query(
            "MATCH (tr:Tryout)-[:HAS_PERFORMANCE]->(p:Performance {id: $id}) RETURN tr.id AS id, tr.status AS status",
            {"id": perf_id},
            single=True,
        )
        if result:
            return TryoutType(**result)
        return None
