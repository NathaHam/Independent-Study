import sqlite3

DB_PATH = "pinball.db"

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS scores (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                machine_id   TEXT    NOT NULL,
                player_slot  INTEGER NOT NULL,
                player_score INTEGER NOT NULL,
                player_name  TEXT,
                created_at   TEXT    NOT NULL
            )
        """)

def add_score(score: dict) -> int :
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute("""
            
            INSERT INTO scores (machine_id, player_slot, player_score, player_name, created_at)
            VALUES (?, ?, ?, ?, ?)""",
            (score["machine_id"], score["player_slot"], score["player_score"], score["player_name"], score["created_at"])

        )
        return cursor.lastrowid

def get_leaderboard(machine_id: str, limit: int = 15) -> list[dict]:
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute("""
            SELECT * FROM scores WHERE machine_id = ? ORDER BY player_score DESC LIMIT ?
            """,
            (machine_id, limit)
    
        )

        scores_db : list[dict] = []
        for row in cursor.fetchall():
            scores_db.append(dict(row))

        return scores_db
