from fastapi import FastAPI

app = FastAPI(title = "Connected Pinball")

@app.get("/health")
def health():
    return {"status": "ok"}