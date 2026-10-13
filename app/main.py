from datetime import datetime

from fastapi import FastAPI, Query
from pydantic import BaseModel, Field

from app import storage

app = FastAPI(title = "Connected Pinball")

storage.init_db()


class ScoreIn(BaseModel):
    machine_id : str
    player_slot : int = Field(ge=1, le=4)
    player_score : int = Field(ge = 0)
    player_name: str | None = Field(default=None, max_length = 10)


@app.get("/health")
def health():
    return {"status": "ok"}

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
    return new_score


@app.get("/machines/{machine_id}/leaderboard")
def get_leaderboard(machine_id: str, limit: int = Query(default = 15, ge = 1, le = 20)):

    return storage.get_leaderboard(machine_id, limit)