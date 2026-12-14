from fastapi import FastAPI

from app.routes import router as calculate_router

app = FastAPI(title="Moto Fuel Cost API")

app.include_router(calculate_router)

@app.get("/health")
def health_check():
    return {"status": "ok"}