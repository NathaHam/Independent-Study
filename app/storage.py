import sqlite3

DB_PATH = "pinball.db"

def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():

    with get_connection() as conn:
        
        conn.execute("""
            CREATE TABLE IF NOT EXISTS machine (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                serial_number   TEXT    UNIQUE NOT NULL,
                model           TEXT    NOT NULL,
                created_at      TEXT    NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS player (
                id               INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name       TEXT,
                last_name        TEXT,
                nickname         TEXT    NOT NULL,
                date_of_birth    TEXT,
                created_at       TEXT    NOT NULL,
                token            TEXT    UNIQUE NOT NULL
            )
        """)


        conn.execute("""
            CREATE TABLE IF NOT EXISTS game (

                id                      INTEGER PRIMARY KEY AUTOINCREMENT,
                machine_id              INTEGER NOT NULL,
                status                  TEXT    NOT NULL    DEFAULT 'waiting',
                created_at              TEXT    NOT NULL,
                started_at              TEXT,
                ended_at                TEXT,
                last_seen_at            TEXT,

                FOREIGN KEY (machine_id)    REFERENCES machine(id)
                    
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS pairing (
        
                id                      INTEGER PRIMARY KEY AUTOINCREMENT,
                code                    TEXT UNIQUE NOT NULL,
                game_id                 INTEGER    NOT NULL,
                slot                    INTEGER    NOT NULL,
                player_id               INTEGER,
                created_at              TEXT    NOT NULL,
                used_at                 TEXT,

                FOREIGN KEY (game_id)    REFERENCES game(id),
                FOREIGN KEY (player_id)  REFERENCES player(id)
                            
            )
        """)


        conn.execute("""
            CREATE TABLE IF NOT EXISTS score (
                id                              INTEGER PRIMARY KEY AUTOINCREMENT,
                machine_id                      INTEGER                         NOT NULL,
                player_id                       INTEGER,
                game_id                         INTEGER,
                player_slot                     INTEGER                         NOT NULL,
                player_score                    INTEGER                         NOT NULL,
                player_nickname                 TEXT,
                created_at                      TEXT                            NOT NULL,
                FOREIGN KEY (machine_id)        REFERENCES machine(id),
                FOREIGN KEY (player_id)         REFERENCES player(id),
                FOREIGN KEY (game_id)           REFERENCES game(id)
            )
        """)
        

def add_score(score: dict) -> int :
    with get_connection() as conn:
        cursor = conn.execute("""
            
            INSERT INTO score (machine_id, player_id, player_slot, player_score, player_nickname, created_at)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (score["machine_id"], score["player_id"], score["player_slot"], score["player_score"], score["player_nickname"], score["created_at"])

        )
        return cursor.lastrowid

def get_leaderboard(machine_id: int, limit: int = 15) -> list[dict]:
    with get_connection() as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute("""
            SELECT * FROM score WHERE machine_id = ? ORDER BY player_score DESC LIMIT ?
            """,
            (machine_id, limit)
    
        )

        scores_db : list[dict] = []
        for row in cursor.fetchall():
            scores_db.append(dict(row))

        return scores_db

def add_machine(machine: dict) -> int:

    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO machine (serial_number, model, created_at)
            VALUES(?, ?, ?)""",
            (machine["serial_number"], machine["model"], machine["created_at"])
        )

    return cursor.lastrowid

def search_machine(serial_number : str) -> int | None :

    with get_connection() as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute("""
            SELECT id FROM machine WHERE serial_number = ?
            """,
            (serial_number,)
    
        )
        row = cursor.fetchone()

        if row is None:
            return None
        
        return row["id"]


def add_game(machine_id: int, created_at: str) -> int:

    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO game (machine_id, created_at)
            VALUES (?, ?) """,
            (machine_id, created_at)
        )

    return cursor.lastrowid

def add_pairing(game_id: int, slot: int, code: str, created_at: str) -> int:

    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO pairing (code, game_id, slot, created_at)
            VALUES (?, ?, ?, ?) """,
            (code, game_id, slot, created_at)
        )

    return cursor.lastrowid

def find_pairing(code: str) -> dict | None:

    with get_connection() as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute("""
            SELECT * FROM pairing WHERE code = ? """,
            (code, )
        )

    row = cursor.fetchone()

    if row is None:
        return None
    
    return dict(row)

def get_game(game_id: int) -> dict | None:

    with get_connection() as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute("""
            SELECT * FROM game WHERE id = ? """,
            (game_id, )
        )

    row = cursor.fetchone()

    if row is None:
        return None

    return dict(row)

def add_player(nickname: str, token: str, created_at: str) -> int:

    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO player (nickname, token, created_at)
            VALUES (?, ?, ?) """,
            (nickname, token, created_at)
        )

    return cursor.lastrowid

def use_pairing(player_id: int, used_at: str, pairing_id: int):
    with get_connection() as conn:
        conn.execute("""
            UPDATE pairing SET player_id = ?, used_at = ? WHERE id = ? """,
            (player_id, used_at, pairing_id)
        )

def list_of_player(game_id: int) -> list[dict] :
    with get_connection() as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute("""
            SELECT pairing.slot, player.nickname FROM pairing JOIN player 
            ON pairing.player_id = player.id WHERE pairing.game_id = ? ORDER BY pairing.slot """,
            (game_id, )
        )

    player_db : list[dict] = []
    for row in cursor.fetchall():
        player_db.append(dict(row))
    
    return player_db

def get_free_code(game_id: int) -> str | None:
    with get_connection() as conn:
        cursor = conn.execute("""
            SELECT code FROM pairing WHERE game_id = ? AND player_id IS NULL """,
            (game_id, )
        )

    row = cursor.fetchone()

    if row is None:
        return None
    
    return row[0]

def update_start_game(game_id: int, started_at: str):
    with get_connection() as conn:
        conn.execute("""
            UPDATE game SET status = ?, started_at = ? WHERE id = ? """,
            ("playing", started_at, game_id)
        )