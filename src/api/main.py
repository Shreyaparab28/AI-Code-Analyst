from fastapi import FastAPI
from src.db.session import init_db
from src.api.routers import qa, index, search
from src.api.routers import upload  # optional zip upload
from src.api.routers import ingest_ask

app = FastAPI(title="AI Code Analyst (Free Stack)")

# Keep your existing routers
app.include_router(index.router)
app.include_router(search.router)
app.include_router(ingest_ask.router)

# New/updated QA + optional upload
app.include_router(qa.router)
app.include_router(upload.router)

@app.on_event("startup")
def on_startup():
    init_db()

@app.get("/")
def root():
    return {"ok": True, "service": "ai-code-analyst"}
