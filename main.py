# main.py
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from contextlib import asynccontextmanager
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import uvicorn

from mvp.pos import Base, Product
from routers.pos import router as pos_router
from services.bitnet_iot import bitnet_service

DATABASE_URL = "sqlite:///./juniorclimbs.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False}, future=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

security = HTTPBasic()

def get_current_user(credentials: HTTPBasicCredentials = Depends(security)):
    if credentials.username != "coach" or credentials.password != "juniorclimbs2026":
        raise HTTPException(status_code=401, detail="Invalid coach credentials")
    return credentials.username

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    db = SessionLocal()
    try:
        if db.query(Product).count() == 0:
            seed = [
                Product(sku="DP-DAY", name="Full Day Pass", category="day_pass", price_cents=2800, stock=200, description="Unlimited climbing access"),
                Product(sku="CHALK-8", name="Chalk 8oz Block", category="chalk", price_cents=950, stock=120, description="Premium gym chalk"),
                Product(sku="SHOE-RENT", name="Rental Climbing Shoes", category="shoes", price_cents=1450, stock=65, description="Beginner rental shoes"),
                Product(sku="SHOE-PERF", name="Performance Lace Shoes", category="shoes", price_cents=2150, stock=35, description="Advanced shoes"),
            ]
            db.add_all(seed)
            db.commit()
            print("[POS] Initial climbing gym inventory seeded")
    finally:
        db.close()
    bitnet_service.start()
    yield
    bitnet_service.stop()

app = FastAPI(title="JuniorClimbs", version="0.5.0-edge", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:8000", "http://localhost:8000", "http://127.0.0.1:1420", "tauri://localhost"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(pos_router)

@app.get("/")
def root():
    return {"message": "JuniorClimbs edge-native POS + BitNet IoT live", "offline_ledger": True, "bitnet": "active"}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)