"""
Seed Data
---------
Populates Neo4j with sample data for demonstration and testing.

Project adjustments:
- One Piece theme retained
- Jokes removed for a cleaner academic submission
- Total students reduced to 15
- No team_name field used
- Performance records are created for all completed tryouts
  (i.e. selected and rejected), but not for pending applied tryouts
- One team is intentionally filled to max capacity for validation testing

Run this file directly:
    python -m src.seed_data
"""

from .db import run_query


def clear_database():
    """Remove all nodes and relationships for a fresh start."""
    run_query("MATCH (n) DETACH DELETE n")
    print("✓ Database cleared.")


def create_constraints():
    """Create uniqueness constraints using Neo4j 5+ syntax."""
    constraints = [
        "CREATE CONSTRAINT IF NOT EXISTS FOR (s:Student) REQUIRE s.id IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (sp:Sport) REQUIRE sp.id IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (t:Team) REQUIRE t.id IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (tr:Tryout) REQUIRE tr.id IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (p:Performance) REQUIRE p.id IS UNIQUE",
    ]
    for constraint in constraints:
        run_query(constraint)
    print("✓ Constraints created.")


def seed_students():
    """Insert 15 One Piece themed students."""
    students = [
        {"id": 1, "name": "Monkey D. Luffy", "email": "luffy@grandline.com"},
        {"id": 2, "name": "Roronoa Zoro", "email": "zoro@grandline.com"},
        {"id": 3, "name": "Nami", "email": "nami@grandline.com"},
        {"id": 4, "name": "Usopp", "email": "usopp@grandline.com"},
        {"id": 5, "name": "Vinsmoke Sanji", "email": "sanji@grandline.com"},
        {"id": 6, "name": "Tony Tony Chopper", "email": "chopper@grandline.com"},
        {"id": 7, "name": "Nico Robin", "email": "robin@grandline.com"},
        {"id": 8, "name": "Franky", "email": "franky@grandline.com"},
        {"id": 9, "name": "Brook", "email": "brook@grandline.com"},
        {"id": 10, "name": "Jinbe", "email": "jinbe@grandline.com"},
        {"id": 11, "name": "Portgas D. Ace", "email": "ace@grandline.com"},
        {"id": 12, "name": "Sabo", "email": "sabo@grandline.com"},
        {"id": 13, "name": "Trafalgar Law", "email": "law@grandline.com"},
        {"id": 14, "name": "Boa Hancock", "email": "hancock@grandline.com"},
        {"id": 15, "name": "Dracule Mihawk", "email": "mihawk@grandline.com"},
    ]

    for student in students:
        run_query(
            """
            MERGE (s:Student {id: $id})
            SET s.name = $name,
                s.email = $email
            """,
            student,
        )
    print(f"✓ {len(students)} students seeded.")


def seed_sports():
    """Insert sports data."""
    sports = [
        {"id": 1, "name": "Basketball", "category": "indoor"},
        {"id": 2, "name": "Football", "category": "outdoor"},
        {"id": 3, "name": "Cricket", "category": "outdoor"},
    ]

    for sport in sports:
        run_query(
            """
            MERGE (sp:Sport {id: $id})
            SET sp.name = $name,
                sp.category = $category
            """,
            sport,
        )
    print(f"✓ {len(sports)} sports seeded.")


def seed_teams():
    """
    Insert teams.

    Team 1 is intentionally filled to capacity through selected tryouts
    so max player validation can be demonstrated easily.
    """
    teams = [
        {"id": 1, "sport_id": 1, "coach_name": "Coach Rayleigh", "max_players": 3},
        {"id": 2, "sport_id": 2, "coach_name": "Coach Whitebeard", "max_players": 7},
        {"id": 3, "sport_id": 1, "coach_name": "Coach Garp", "max_players": 5},
        {"id": 4, "sport_id": 2, "coach_name": "Coach Dragon", "max_players": 5},
        {"id": 5, "sport_id": 3, "coach_name": "Coach Shanks", "max_players": 8},
        {"id": 6, "sport_id": 3, "coach_name": "Coach Sengoku", "max_players": 4},
    ]

    for team in teams:
        run_query(
            """
            MERGE (t:Team {id: $id})
            SET t.coach_name = $coach_name,
                t.max_players = $max_players
            WITH t
            MATCH (sp:Sport {id: $sport_id})
            MERGE (t)-[:FOR_SPORT]->(sp)
            """,
            team,
        )
    print(f"✓ {len(teams)} teams seeded.")


def seed_tryouts():
    """
    Insert tryouts.

    Status distribution:
    - selected: completed and accepted
    - rejected: completed but not accepted
    - applied: pending evaluation

    Team 1 has exactly 3 selected players and max_players = 3,
    making it useful for max player validation testing.
    """
    tryouts = [
        # Basketball - Team 1 (max_players: 3)
        {"id": 1, "student_id": 1, "team_id": 1, "status": "selected"},
        {"id": 2, "student_id": 3, "team_id": 1, "status": "selected"},
        {"id": 3, "student_id": 7, "team_id": 1, "status": "selected"},
        {"id": 16, "student_id": 10, "team_id": 1, "status": "applied"},

        # Basketball - Team 3
        {"id": 4, "student_id": 8, "team_id": 3, "status": "applied"},
        {"id": 5, "student_id": 14, "team_id": 3, "status": "rejected"},

        # Football - Team 2
        {"id": 6, "student_id": 5, "team_id": 2, "status": "selected"},
        {"id": 7, "student_id": 6, "team_id": 2, "status": "selected"},
        {"id": 8, "student_id": 10, "team_id": 2, "status": "applied"},

        # Football - Team 4
        {"id": 9, "student_id": 9, "team_id": 4, "status": "rejected"},
        {"id": 10, "student_id": 11, "team_id": 4, "status": "applied"},

        # Cricket - Team 5
        {"id": 11, "student_id": 2, "team_id": 5, "status": "selected"},
        {"id": 12, "student_id": 4, "team_id": 5, "status": "selected"},
        {"id": 13, "student_id": 13, "team_id": 5, "status": "selected"},

        # Cricket - Team 6
        {"id": 14, "student_id": 12, "team_id": 6, "status": "applied"},
        {"id": 15, "student_id": 15, "team_id": 6, "status": "rejected"},
    ]

    for tryout in tryouts:
        run_query(
            """
            MERGE (tr:Tryout {id: $id})
            SET tr.status = $status
            WITH tr
            MATCH (s:Student {id: $student_id})
            MERGE (s)-[:HAS_TRYOUT]->(tr)
            WITH tr
            MATCH (t:Team {id: $team_id})
            MERGE (tr)-[:FOR_TEAM]->(t)
            """,
            tryout,
        )
    print(f"✓ {len(tryouts)} tryouts seeded.")


def seed_performances():
    """
    Insert performance records for all completed tryouts only.

    Completed tryouts = selected or rejected
    Pending applied tryouts do not yet have performance entries.
    """
    performances = [
        # Team 1 selected
        {
            "id": 1,
            "tryout_id": 1,
            "score": 96.0,
            "remarks": "Excellent agility, coordination, and finishing ability.",
        },
        {
            "id": 2,
            "tryout_id": 2,
            "score": 91.5,
            "remarks": "Strong court awareness and good passing accuracy.",
        },
        {
            "id": 3,
            "tryout_id": 3,
            "score": 89.0,
            "remarks": "Consistent performance with strong tactical decision-making.",
        },

        # Team 3 rejected
        {
            "id": 4,
            "tryout_id": 5,
            "score": 58.0,
            "remarks": "Average technical performance; improvement needed in teamwork.",
        },

        # Team 2 selected
        {
            "id": 5,
            "tryout_id": 6,
            "score": 94.0,
            "remarks": "Strong pace, control, and finishing under pressure.",
        },
        {
            "id": 6,
            "tryout_id": 7,
            "score": 88.5,
            "remarks": "Good stamina and positioning throughout the trial.",
        },

        # Team 4 rejected
        {
            "id": 7,
            "tryout_id": 9,
            "score": 52.0,
            "remarks": "Limited impact during the tryout; needs better coordination.",
        },

        # Team 5 selected
        {
            "id": 8,
            "tryout_id": 11,
            "score": 92.0,
            "remarks": "Strong shot timing and controlled execution.",
        },
        {
            "id": 9,
            "tryout_id": 12,
            "score": 95.5,
            "remarks": "Excellent accuracy and consistent match awareness.",
        },
        {
            "id": 10,
            "tryout_id": 13,
            "score": 90.0,
            "remarks": "Very good composure and balanced all-round performance.",
        },

        # Team 6 rejected
        {
            "id": 11,
            "tryout_id": 15,
            "score": 60.0,
            "remarks": "Adequate individual skill, but overall selection criteria not met.",
        },
    ]

    for performance in performances:
        run_query(
            """
            MERGE (perf:Performance {id: $id})
            SET perf.score = $score,
                perf.remarks = $remarks
            WITH perf
            MATCH (tr:Tryout {id: $tryout_id})
            MERGE (tr)-[:HAS_PERFORMANCE]->(perf)
            """,
            performance,
        )
    print(f"✓ {len(performances)} performance records seeded.")


def seed_all():
    """Run the complete seeding pipeline."""
    print("\n── Seeding Sports Team Recruitment Portal Database ──")
    clear_database()
    create_constraints()
    seed_students()
    seed_sports()
    seed_teams()
    seed_tryouts()
    seed_performances()
    print("── Seeding complete. Database is ready for testing. ──\n")


if __name__ == "__main__":
    seed_all()
