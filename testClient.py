import httpx

API = "http://127.0.0.1:8000"


scores_test = [
                ("flipper-01", 4200),
                ("flipper-02", 3000),
                ("flipper-01", 6000),
                ("flipper-01", 2000),
                ]

for machine, value in scores_test:
    r = httpx.post(
        f"{API}/scores", 
        json={"machine_id": machine, "player_slot": 1, "player_score": value}
    )
    print(r.status_code, r.json())


classement = httpx.get(f"{API}/machines/flipper-01/leaderboard").json()

for rang, s in enumerate(classement, start = 1):
    print(f"N° {rang} : {s["player_score"]} pts")