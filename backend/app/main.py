from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from . import models, schemas, database
from .database import engine

# Create tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="RBAC Admin Console")

# CORS
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://localhost:5174",
    "http://127.0.0.1:5174",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "RBAC Admin Console API"}

# Include Routers
from .api import auth, users, roles, security, audit, editor, admin, superadmin

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(roles.router)
app.include_router(security.router)
app.include_router(audit.router)

# New CMS Routers
app.include_router(editor.router)
app.include_router(admin.router)
app.include_router(superadmin.router)

from .api import workspace
app.include_router(workspace.router)

# Multi-Instance CMS Routers
from .api import instances, deltas, snapshots, promotions, sync, dashboard
app.include_router(instances.router)
app.include_router(deltas.router)
app.include_router(snapshots.router)
app.include_router(promotions.router)
app.include_router(sync.router)
app.include_router(dashboard.router)

from .services.init_service import init_db_data

@app.on_event("startup")
async def startup_event():
    init_db_data()
