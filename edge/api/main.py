from fastapi import FastAPI

app = FastAPI(
    title="NeXusEdge API",
    description="Distributed Edge Intelligence Platform",
    version="1.0.0"
)

@app.get("/")
def root():
    return {
        "platform": "NeXusEdge",
        "status": "Running",
        "version": "1.0.0"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy"
    }

@app.get("/info")
def info():
    return {
        "name": "NeXusEdge",
        "device": "Raspberry Pi",
        "api": "FastAPI"
    }
