from datetime import datetime
import secrets


from fastapi import FastAPI, Query, Response, HTTPException
from pydantic import BaseModel, Field

from app import storage

app = FastAPI(title = "Connected Pinball")
PUBLIC_URL = "http://127.0.0.1:8000" 

storage.init_db()


class ScoreIn(BaseModel):
    machine_id : int
    player_id : int | None = None
    player_slot : int = Field(ge=1, le=4)
    player_score : int = Field(ge = 0)
    player_nickname: str | None = Field(default=None, max_length = 10)

class MachineIn(BaseModel):
    serial_number : str = Field(max_length = 15)
    model : str = Field(max_length = 50)


@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/scores", status_code = 201)
def create_score(data: ScoreIn):
    new_score = {
        "machine_id": data.machine_id,
        "player_id": data.player_id,
        "player_slot": data.player_slot,
        "player_score": data.player_score,
        "player_nickname": data.player_nickname,
        "created_at": datetime.now().isoformat(),
    }
    new_score["id"] = storage.add_score(new_score)
    return new_score


@app.get("/machines/{machine_id}/leaderboard")
def get_leaderboard(machine_id: int, limit: int = Query(default = 15, ge = 1, le = 20)):

    return storage.get_leaderboard(machine_id, limit)

@app.post("/machines")
def create_machine(data: MachineIn, response: Response):

    new_machine = {
        "serial_number": data.serial_number,
        "model": data.model,
        "created_at": datetime.now().isoformat()
    }

    machine_id = storage.search_machine(new_machine["serial_number"])

    if machine_id is None:
        new_machine["id"] = storage.add_machine(new_machine)
        response.status_code = 201
    else:
        new_machine["id"] = machine_id
        response.status_code = 200
    
    return new_machine

@app.get("/machines/{machine_id}/pairing-test")
def get_pairing_test(machine_id : int) -> dict:
    return {"pair_url": f"http://test/pair/machine-{machine_id}/"}


@app.post("/machines/{machine_id}/games", status_code = 201)
def create_game(machine_id: int) -> dict:

    code = secrets.token_urlsafe(16)

    new_game={
        "machine_id": machine_id,
        "status": "waiting",
        "created_at": datetime.now().isoformat(),
        "pair_url": f"{PUBLIC_URL}/pair/{code}"
    }

    new_game["id"] = storage.add_game(machine_id, new_game["created_at"])

    storage.add_pairing(new_game["id"], 1, code, datetime.now().isoformat())

    return new_game

@app.post("/pair/{code}")
def find_pairing(code: str) -> dict:
    pairing = storage.find_pairing(code)

    if pairing is None:
        raise HTTPException(status_code = 404, detail = "Unknown token")

    return pairing