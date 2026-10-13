import json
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

def saveScores(scores_db):

    i = 0
    with open("backup.txt", "w", encoding="utf-8") as f:
        
        while i < len(scores_db):
            f.write(json.dumps(scores_db[i]))
            f.write("\n")
            i+=1

def loadScores() -> list[dict]:

    scores_db : list[dict] = []

    try:
        with open("backup.txt", "r", encoding="utf-8") as f:
            for lines in f:
                line = lines.strip()
                if(line != ""):
                    scores_db.append(json.loads(line))
        return scores_db

    except FileNotFoundError:
        return scores_db