from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="EOSP API",
    version="0.1.0",
    description="API for the Enterprise Offensive Security Program learning platform.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "eosp-api"}

@app.get("/api/v1", tags=["meta"])
async def api_root() -> dict[str, str]:
    return {"name": "EOSP API", "version": "0.1.0"}
