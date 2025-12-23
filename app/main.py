from fastapi import FastAPI
from app.database.connections import engine, Base
from fastapi.middleware.cors import CORSMiddleware
from app.database import models
from app.auth.routes import router as auth_router
from app.memories.routes import router as memories_router
Base.metadata.create_all(bind=engine)
app = FastAPI(title="Ai memory jogger")

app.include_router(auth_router,prefix="/api/auth", tags=["auth"])
app.include_router(memories_router,prefix="/api/memories", tags=["memories"])

cors_origins = [
    "http://localhost:3000",
    "http://localhost:3001",
    "http://localhost:5173",  # Vite default port
    "http://127.0.0.1:3000",
    "http://127.0.0.1:3001",
    "http://127.0.0.1:5173",  # Vite default port
]


app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
 return {"message":"Fast Api Running"}

