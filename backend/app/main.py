from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.location_routes import router as locations_router
from app.price_routes import router as prices_router
from app.routes import router as calculate_router

FRONTEND_DIR = Path(__file__).resolve().parent.parent.parent / "frontend"

app = FastAPI(title="Moto Fuel Cost API")

app.include_router(calculate_router)
app.include_router(prices_router)
app.include_router(locations_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}


app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")