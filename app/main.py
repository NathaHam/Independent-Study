from datetime import datetime

from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title = "Connected Pinball")

scores_db : list[dict] = []


class ScoreIn(BaseModel):
    machine_id : str
    player_slot : int = Field(ge=1, le=4)
    player_score : int = Field(ge = 0)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/scores", status_code = 201)
def create_score(data: ScoreIn):
    new_score = {
        "id": len(scores_db) + 1,
        "machine_id": data.machine_id,
        "player_slot": data.player_slot,
        "score": data.player_score,
        "created_at": datetime.now().isoformat(),
    }
    scores_db.append(new_score)
    return new_score
