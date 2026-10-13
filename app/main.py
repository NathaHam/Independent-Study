from datetime import datetime

from fastapi import FastAPI
from pydantic import BaseModel, Field

from app import storage

app = FastAPI(title = "Connected Pinball")

storage.init_db()
scores_db = storage.loadScores()

def get_score(s):
    return s["player_score"]


class ScoreIn(BaseModel):
    machine_id : str
    player_slot : int = Field(ge=1, le=4)
    player_score : int = Field(ge = 0)
    player_name: str | None = Field(default=None, max_length = 10)


@app.get("/health")
def health():
    return {"status": "ok"}


# @app.post("/scores", status_code = 201)
# def create_score(data: ScoreIn):
#     new_score = {
#         "id": len(scores_db) + 1,
#         "machine_id": data.machine_id,
#         "player_slot": data.player_slot,
#         "player_score": data.player_score,
#         "player_name": data.player_name,
#         "created_at": datetime.now().isoformat(),
#     }
#     scores_db.append(new_score)
#     storage.saveScores(scores_db)
#     return new_score

@app.post("/scores", status_code = 201)
def create_score(data: ScoreIn):
    new_score = {
        "machine_id": data.machine_id,
        "player_slot": data.player_slot,
        "player_score": data.player_score,
        "player_name": data.player_name,
        "created_at": datetime.now().isoformat(),
    }
    new_score["id"] = storage.add_score(new_score)
    scores_db.append(new_score)
    storage.saveScores(scores_db)
    return new_score


@app.get("/machines/{machine_id}/leaderboard")
def get_leaderboard(machine_id: str, limit: int = 10):
    machine_scores = []
    for s in scores_db:
        if s["machine_id"] == machine_id:
            machine_scores.append(s)

    machine_scores.sort(key=get_score, reverse=True)

    return machine_scores[:limit]
