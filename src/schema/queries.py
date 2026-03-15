"""
GraphQL Queries
---------------
Root Query class with resolvers for listing and fetching data.
Each resolver delegates to the services layer.
"""

import graphene
from .types import StudentType, SportType, TeamType, TryoutType, PerformanceType
from ..services import (
    list_students,
    list_sports,
    list_teams,
    list_tryouts,
    list_performances,
    get_team_roster,
    get_tryouts_by_student,
)


class Query(graphene.ObjectType):
    """Root Query – all read operations go here."""

    # ── List queries ──────────────────────────────────────────────
    students = graphene.List(StudentType, description="Get all students")
    sports = graphene.List(SportType, description="Get all sports")
    teams = graphene.List(TeamType, description="Get all teams with their sport")
    tryouts = graphene.List(TryoutType, description="Get all tryouts with student and team")
    performances = graphene.List(PerformanceType, description="Get all performance records")

    # ── Filtered queries ──────────────────────────────────────────
    team_roster = graphene.List(
        StudentType,
        team_id=graphene.Int(required=True),
        description="Get the roster (selected students) for a specific team",
    )
    team_players = graphene.List(
        StudentType,
        team_id=graphene.Int(required=True),
        description="Get all students (any status) for a specific team",
    )
    tryouts_by_student = graphene.List(
        TryoutType,
        student_id=graphene.Int(required=True),
        description="Get all tryouts for a specific student",
    )

    # ── Resolvers ─────────────────────────────────────────────────

    def resolve_students(self, info):
        return list_students()

    def resolve_sports(self, info):
        return list_sports()

    def resolve_teams(self, info):
        return list_teams()

    def resolve_tryouts(self, info):
        return list_tryouts()

    def resolve_performances(self, info):
        return list_performances()

    def resolve_team_roster(self, info, team_id):
        return get_team_roster(team_id)

    def resolve_team_players(self, info, team_id):
        from ..services import get_team_players
        return get_team_players(team_id)

    def resolve_tryouts_by_student(self, info, student_id):
        return get_tryouts_by_student(student_id)
