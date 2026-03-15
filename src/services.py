"""
Service Layer
-------------
Contains all the business logic for the recruitment portal.
Each function validates inputs, runs the appropriate Cypher query,
and returns the result (or raises an error with a clear message).
"""

from .db import run_query

# ─── Valid constants ──────────────────────────────────────────────
VALID_TRYOUT_STATUSES = {"applied", "selected", "rejected"}
VALID_SPORT_CATEGORIES = {"indoor", "outdoor"}


# ═══════════════════════════════════════════════════════════════════
# READ OPERATIONS
# ═══════════════════════════════════════════════════════════════════

def list_students():
    """Return all students."""
    return run_query("MATCH (s:Student) RETURN s.id AS id, s.name AS name, s.email AS email ORDER BY s.id")


def list_sports():
    """Return all sports."""
    return run_query("MATCH (sp:Sport) RETURN sp.id AS id, sp.name AS name, sp.category AS category ORDER BY sp.id")


def list_teams():
    """Return all teams with their linked sport info."""
    return run_query(
        """
        MATCH (t:Team)-[:FOR_SPORT]->(sp:Sport)
        RETURN t.id AS id, t.coach_name AS coach_name, t.max_players AS max_players,
               sp.id AS sport_id, sp.name AS sport_name, sp.category AS sport_category
        ORDER BY t.id
        """
    )


def list_tryouts():
    """Return all tryouts with linked student and team info."""
    return run_query(
        """
        MATCH (s:Student)-[:HAS_TRYOUT]->(tr:Tryout)-[:FOR_TEAM]->(t:Team)
        RETURN tr.id AS id, tr.status AS status,
               s.id AS student_id, s.name AS student_name, s.email AS student_email,
               t.id AS team_id, t.coach_name AS team_coach_name, t.max_players AS team_max_players
        ORDER BY tr.id
        """
    )


def list_performances():
    """Return all performance records with tryout info."""
    return run_query(
        """
        MATCH (tr:Tryout)-[:HAS_PERFORMANCE]->(p:Performance)
        RETURN p.id AS id, p.score AS score, p.remarks AS remarks,
               tr.id AS tryout_id, tr.status AS tryout_status
        ORDER BY p.id
        """
    )


def get_team_roster(team_id):
    """
    Return the roster for a given team.
    Only students whose tryout status is 'selected' are included.
    """
    return run_query(
        """
        MATCH (s:Student)-[:HAS_TRYOUT]->(tr:Tryout)-[:FOR_TEAM]->(t:Team {id: $team_id})
        WHERE tr.status = 'selected'
        RETURN s.id AS id, s.name AS name, s.email AS email
        ORDER BY s.id
        """,
        {"team_id": team_id},
    )


def get_tryouts_by_student(student_id):
    """Return all tryouts for a specific student."""
    return run_query(
        """
        MATCH (s:Student {id: $student_id})-[:HAS_TRYOUT]->(tr:Tryout)-[:FOR_TEAM]->(t:Team)
        RETURN tr.id AS id, tr.status AS status,
               t.id AS team_id, t.coach_name AS team_coach_name, t.max_players AS team_max_players
        ORDER BY tr.id
        """,
        {"student_id": student_id},
    )


def get_team_players(team_id):
    """Return all students who have a tryout for a given team."""
    return run_query(
        """
        MATCH (s:Student)-[:HAS_TRYOUT]->(tr:Tryout)-[:FOR_TEAM]->(t:Team {id: $team_id})
        RETURN s.id AS id, s.name AS name, s.email AS email, tr.status AS status
        ORDER BY s.id
        """,
        {"team_id": team_id},
    )


# ═══════════════════════════════════════════════════════════════════
# WRITE OPERATIONS (Mutations)
# ═══════════════════════════════════════════════════════════════════

def create_student(name, email):
    """Create a new Student node and return it."""
    # Generate a simple incremental ID
    max_id = run_query("MATCH (s:Student) RETURN COALESCE(MAX(s.id), 0) AS max_id", single=True)
    new_id = max_id["max_id"] + 1

    run_query(
        "CREATE (s:Student {id: $id, name: $name, email: $email})",
        {"id": new_id, "name": name, "email": email},
    )
    return {"id": new_id, "name": name, "email": email}


def create_sport(name, category):
    """Create a new Sport node after validating the category."""
    if category not in VALID_SPORT_CATEGORIES:
        raise ValueError(f"Invalid category '{category}'. Must be one of: {VALID_SPORT_CATEGORIES}")

    max_id = run_query("MATCH (sp:Sport) RETURN COALESCE(MAX(sp.id), 0) AS max_id", single=True)
    new_id = max_id["max_id"] + 1

    run_query(
        "CREATE (sp:Sport {id: $id, name: $name, category: $category})",
        {"id": new_id, "name": name, "category": category},
    )
    return {"id": new_id, "name": name, "category": category}


def create_team(sport_id, coach_name, max_players):
    """Create a new Team node linked to a Sport."""
    # Check sport exists
    sport = run_query("MATCH (sp:Sport {id: $id}) RETURN sp.id AS id", {"id": sport_id}, single=True)
    if not sport:
        raise ValueError(f"Sport with id {sport_id} does not exist.")

    max_id = run_query("MATCH (t:Team) RETURN COALESCE(MAX(t.id), 0) AS max_id", single=True)
    new_id = max_id["max_id"] + 1

    run_query(
        """
        CREATE (t:Team {id: $id, coach_name: $coach_name, max_players: $max_players})
        WITH t
        MATCH (sp:Sport {id: $sport_id})
        CREATE (t)-[:FOR_SPORT]->(sp)
        """,
        {"id": new_id, "sport_id": sport_id, "coach_name": coach_name, "max_players": max_players},
    )
    return {"id": new_id, "sport_id": sport_id, "coach_name": coach_name, "max_players": max_players}


def apply_tryout(student_id, team_id):
    """
    Apply a student to a team for tryout.

    Validations:
      1. Student must exist
      2. Team must exist
      3. Student must not already have a tryout for this team
    """
    # 1. Check student exists
    student = run_query("MATCH (s:Student {id: $id}) RETURN s.id AS id", {"id": student_id}, single=True)
    if not student:
        raise ValueError(f"Student with id {student_id} does not exist.")

    # 2. Check team exists
    team = run_query("MATCH (t:Team {id: $id}) RETURN t.id AS id", {"id": team_id}, single=True)
    if not team:
        raise ValueError(f"Team with id {team_id} does not exist.")

    # 3. Check for duplicate tryout
    existing = run_query(
        """
        MATCH (s:Student {id: $student_id})-[:HAS_TRYOUT]->(tr:Tryout)-[:FOR_TEAM]->(t:Team {id: $team_id})
        RETURN tr.id AS id
        """,
        {"student_id": student_id, "team_id": team_id},
        single=True,
    )
    if existing:
        raise ValueError(f"Student {student_id} has already applied for team {team_id}.")

    # 4. Enforce max processed players (selected or rejected)
    res = run_query(
        """
        MATCH (t:Team {id: $team_id})
        OPTIONAL MATCH (tr:Tryout)-[:FOR_TEAM]->(t)
        WITH t, (CASE WHEN tr.status IN ['selected', 'rejected'] THEN 1 ELSE 0 END) AS is_done
        RETURN SUM(is_done) AS count, t.max_players AS max_players
        """,
        {"team_id": team_id},
        single=True,
    )
    
    if res and res["count"] >= res["max_players"]:
        raise ValueError(
            f"Team {team_id} is full; already {res['count']} "
            f"tryouts have been processed (selected or rejected)."
        )

    # Generate new tryout id
    max_id = run_query("MATCH (tr:Tryout) RETURN COALESCE(MAX(tr.id), 0) AS max_id", single=True)
    new_id = max_id["max_id"] + 1

    run_query(
        """
        MATCH (s:Student {id: $student_id}), (t:Team {id: $team_id})
        CREATE (tr:Tryout {id: $id, status: 'applied'})
        CREATE (s)-[:HAS_TRYOUT]->(tr)
        CREATE (tr)-[:FOR_TEAM]->(t)
        """,
        {"id": new_id, "student_id": student_id, "team_id": team_id},
    )
    return {"id": new_id, "student_id": student_id, "team_id": team_id, "status": "applied"}


def update_tryout_status(tryout_id, status):
    """
    Update the status of a tryout.

    Validations:
      4. Status must be one of: applied, selected, rejected
      6. If selecting, check that the team has not exceeded max_players
    """
    # 4. Validate status
    if status not in VALID_TRYOUT_STATUSES:
        raise ValueError(f"Invalid status '{status}'. Must be one of: {VALID_TRYOUT_STATUSES}")

    # Check tryout exists
    tryout = run_query(
        """
        MATCH (tr:Tryout {id: $id})-[:FOR_TEAM]->(t:Team)
        RETURN tr.id AS id, tr.status AS status, t.id AS team_id, t.max_players AS max_players
        """,
        {"id": tryout_id},
        single=True,
    )
    if not tryout:
        raise ValueError(f"Tryout with id {tryout_id} does not exist.")

    # 6. If selecting or rejecting, enforce max capacity
    # A processed slot is used once status is 'selected' or 'rejected'.
    if status in ["selected", "rejected"] and tryout["status"] == "applied":
        res = run_query(
            """
            MATCH (t:Team {id: $team_id})
            OPTIONAL MATCH (tr:Tryout)-[:FOR_TEAM]->(t)
            WITH (CASE WHEN tr.status IN ['selected', 'rejected'] THEN 1 ELSE 0 END) AS is_done, t
            RETURN SUM(is_done) AS count, t.max_players AS max_players
            """,
            {"team_id": tryout["team_id"]},
            single=True,
        )
        if res and res["count"] >= res["max_players"]:
            raise ValueError(
                f"Team {tryout['team_id']} is full; already {res['count']} "
                f"tryouts have been processed (selected or rejected)."
            )

    # Update the status
    run_query("MATCH (tr:Tryout {id: $id}) SET tr.status = $status", {"id": tryout_id, "status": status})
    return {"id": tryout_id, "status": status}


def add_performance(tryout_id, score, remarks=""):
    """
    Add a performance record for a tryout.

    Validations:
      7. Tryout must exist
    """
    # 7. Check tryout exists
    tryout = run_query("MATCH (tr:Tryout {id: $id}) RETURN tr.id AS id", {"id": tryout_id}, single=True)
    if not tryout:
        raise ValueError(f"Tryout with id {tryout_id} does not exist.")

    # Check if performance already exists for this tryout
    existing = run_query(
        "MATCH (tr:Tryout {id: $tryout_id})-[:HAS_PERFORMANCE]->(p:Performance) RETURN p.id AS id",
        {"tryout_id": tryout_id},
        single=True,
    )
    if existing:
        raise ValueError(f"Performance already recorded for tryout {tryout_id}.")

    # Generate id and create
    max_id = run_query("MATCH (p:Performance) RETURN COALESCE(MAX(p.id), 0) AS max_id", single=True)
    new_id = max_id["max_id"] + 1

    run_query(
        """
        MATCH (tr:Tryout {id: $tryout_id})
        CREATE (p:Performance {id: $id, score: $score, remarks: $remarks})
        CREATE (tr)-[:HAS_PERFORMANCE]->(p)
        """,
        {"id": new_id, "tryout_id": tryout_id, "score": score, "remarks": remarks},
    )
    return {"id": new_id, "tryout_id": tryout_id, "score": score, "remarks": remarks}
