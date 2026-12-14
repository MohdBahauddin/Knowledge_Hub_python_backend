
from fastapi import FastAPI

from app.routers.auth import router as auth_router
from app.routers.users import router as users_router
from app.routers.documents import router as documents_router


app = FastAPI(
    title="KnowledgeHub",
    description="AI-Powered Document Intelligence Platform",
    version="1.0.0"
)


# Register application routers
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(documents_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to KnowledgeHub",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "KnowledgeHub"
    }
