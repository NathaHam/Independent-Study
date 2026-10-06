import json

def saveScores(scores_db: list[dict]):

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