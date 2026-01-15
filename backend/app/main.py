from fastapi import FastAPI
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware

from app.db.database import Base, engine
from app.db import models

from app.auth.routes import router as auth_router
from app.projects.routes import router as project_router
from app.projects.diagram_export import router as diagram_export_router  # ✅ NEW

load_dotenv()

app = FastAPI(title="AI System Architecture Designer")

# Create DB tables
Base.metadata.create_all(bind=engine)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:3000",
        "http://localhost:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------
# Auth routes
# --------------------
app.include_router(
    auth_router,
    prefix="/auth",
    tags=["Auth"]
)

# --------------------
# Project routes
# --------------------
app.include_router(
    project_router,
    prefix="/projects",
    tags=["Projects"]
)

# --------------------
# Diagram Export routes (PNG / SVG)
# --------------------
app.include_router(
    diagram_export_router,
    prefix="/projects",
    tags=["Diagram Export"]
)

# --------------------
# Health check
# --------------------
@app.get("/")
def root():
    return {"status": "OK"}
