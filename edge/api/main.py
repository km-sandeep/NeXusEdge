from fastapi import FastAPI

from app.database.database import Base, engine

import app.models.device

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="NeXusEdge API",
    version="1.0.0"
)

@app.get("/")
def root():
    return {
        "message": "NeXusEdge Running"
    }
