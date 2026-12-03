from fastapi import FastAPI

app = FastAPI(title="Moto Fuel Cost API")

@app.get("/health")
def health_check():
    return {"status": "ok"}