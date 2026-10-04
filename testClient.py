import httpx

reponse = httpx.post(
    "http://127.0.0.1:8000/scores",
    json={"machine_id": "flipper-01", "player_slot": 1, "player_score": 4200},
)

print(reponse.status_code)
print(reponse.json())