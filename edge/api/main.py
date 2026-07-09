from fastapi import FastAPI

from app.database.database import Base, engine

import app.models.device

from app.routes.devices import router as device_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="NeXusEdge API",
    version="1.0.0"
)

app.include_router(device_router)


@app.get("/")
def root():
    return {
        "message": "NeXusEdge Running"
    }
