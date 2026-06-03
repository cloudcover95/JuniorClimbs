# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from backend.database import init_db, SessionLocal
from backend.mvp.pos import Product
from backend.routers import athletes as athletes_router, practices as practices_router, pos as pos_router, telemetry as telemetry_router
from backend.services.bitnet_iot import bitnet_service
from backend.services.sync_crdt import crdt_sync_service

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    db = SessionLocal()
    try:
        if db.query(Product).count() == 0:
            db.add_all([
                Product(sku="DP-DAY", name="Full Day Pass", category="day_pass", price_cents=2800, stock=200),
                Product(sku="CHALK-8", name="Chalk 8oz Block", category="chalk", price_cents=950, stock=120)
            ])
            db.commit()
    finally:
        db.close()
    bitnet_service.start()
    crdt_sync_service.start()
    yield
    bitnet_service.stop()
    crdt_sync_service.stop()

app = FastAPI(title="JuniorClimbs", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(athletes_router.router)
app.include_router(practices_router.router)
app.include_router(pos_router.router)
app.include_router(telemetry_router.router)

@app.get("/")
def root():
    return {"message": "JuniorClimbs OS Live", "bitnet": "active", "crdt": "active"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)