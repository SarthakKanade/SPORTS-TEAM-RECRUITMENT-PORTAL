"""
GraphQL Mutations
-----------------
Root Mutation class providing all write operations.
Uses Input types for structured arguments and delegates to services.
"""

import graphene
from .types import StudentType, SportType, TeamType, TryoutType, PerformanceType
from ..services import (
    create_student,
    create_sport,
    create_team,
    apply_tryout,
    update_tryout_status,
    add_performance,
)


# ═══════════════════════════════════════════════════════════════════
# Input Types – structured arguments for mutations
# ═══════════════════════════════════════════════════════════════════

class ApplyTryoutInput(graphene.InputObjectType):
    student_id = graphene.Int(required=True)
    team_id = graphene.Int(required=True)


class UpdateTryoutStatusInput(graphene.InputObjectType):
    tryout_id = graphene.Int(required=True)
    status = graphene.String(required=True)


class AddPerformanceInput(graphene.InputObjectType):
    tryout_id = graphene.Int(required=True)
    score = graphene.Float(required=True)
    remarks = graphene.String(default_value="")


# ═══════════════════════════════════════════════════════════════════
# Mutation Classes
# ═══════════════════════════════════════════════════════════════════

class CreateStudent(graphene.Mutation):
    """Create a new student."""

    class Arguments:
        name = graphene.String(required=True)
        email = graphene.String(required=True)

    Output = StudentType

    def mutate(self, info, name, email):
        result = create_student(name, email)
        return StudentType(
            id=result["id"],
            name=result["name"],
            email=result["email"]
        )


class CreateSport(graphene.Mutation):
    """Create a new sport (category must be 'indoor' or 'outdoor')."""

    class Arguments:
        name = graphene.String(required=True)
        category = graphene.String(required=True)

    Output = SportType

    def mutate(self, info, name, category):
        result = create_sport(name, category)
        return SportType(
            id=result["id"],
            name=result["name"],
            category=result["category"]
        )


class CreateTeam(graphene.Mutation):
    """Create a new team linked to a sport."""

    class Arguments:
        sport_id = graphene.Int(required=True)
        coach_name = graphene.String(required=True)
        max_players = graphene.Int(required=True)

    Output = TeamType

    def mutate(self, info, sport_id, coach_name, max_players):
        result = create_team(sport_id, coach_name, max_players)
        return TeamType(
            id=result["id"],
            coach_name=result["coach_name"],
            max_players=result["max_players"],
        )


class ApplyTryout(graphene.Mutation):
    """Apply a student to a team for tryout."""

    class Arguments:
        input = ApplyTryoutInput(required=True)

    Output = TryoutType

    def mutate(self, info, input):
        result = apply_tryout(input.student_id, input.team_id)
        return TryoutType(id=result["id"], status=result["status"])


class UpdateTryoutStatus(graphene.Mutation):
    """Update the status of a tryout (applied / selected / rejected)."""

    class Arguments:
        input = UpdateTryoutStatusInput(required=True)

    Output = TryoutType

    def mutate(self, info, input):
        result = update_tryout_status(input.tryout_id, input.status)
        return TryoutType(id=result["id"], status=result["status"])


class AddPerformance(graphene.Mutation):
    """Add a performance record for a tryout."""

    class Arguments:
        input = AddPerformanceInput(required=True)

    Output = PerformanceType

    def mutate(self, info, input):
        result = add_performance(input.tryout_id, input.score, input.remarks)
        return PerformanceType(
            id=result["id"],
            score=result["score"],
            remarks=result["remarks"],
        )


# ═══════════════════════════════════════════════════════════════════
# Root Mutation
# ═══════════════════════════════════════════════════════════════════

class Mutation(graphene.ObjectType):
    """Root Mutation – all write operations go here."""

    # Core mutations
    apply_tryout = ApplyTryout.Field()
    update_tryout_status = UpdateTryoutStatus.Field()
    add_performance = AddPerformance.Field()

    # Optional convenience mutations
    create_student = CreateStudent.Field()
    create_sport = CreateSport.Field()
    create_team = CreateTeam.Field()
