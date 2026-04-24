import logging
from fastapi import FastAPI
from dotenv import load_dotenv

load_dotenv()

from app.database.connection import engine, Base
from app.api.webhook import router as webhook_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Campus Cortex AI",
    description="Backend for WhatsApp school communication system",
    version="1.0.0"
)

app.include_router(webhook_router)

@app.get("/")
def health_check():
    return {"status": "ok", "message": "Campus Cortex API is running."}
