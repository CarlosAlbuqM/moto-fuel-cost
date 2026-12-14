from fastapi import FastAPI

from app.price_routes import router as prices_router
from app.routes import router as calculate_router

app = FastAPI(title="Moto Fuel Cost API")

app.include_router(calculate_router)
app.include_router(prices_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}