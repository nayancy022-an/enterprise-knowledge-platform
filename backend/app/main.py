
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.v1 import documents, chat
from app.api.v1 import auth


app = FastAPI(
    title=settings.app_name,
    description="An AI-powered enterprise knowledge assistant",
    version="1.0.0"
)


# Configure CORS
# Configure CORS
cors_origins = [
    origin.strip()
    for origin in settings.cors_origins.split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
app.include_router(documents.router)
app.include_router(chat.router)
app.include_router(auth.router)


@app.get("/", tags=["General"])
async def home():
    return {
        "message": "Enterprise Knowledge Platform is running!",
        "environment": settings.environment
    }


@app.get("/health", tags=["General"])
async def health():
    return {
        "status": "healthy",
        "environment": settings.environment
    }
