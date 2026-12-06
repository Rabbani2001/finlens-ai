
from fastapi import FastAPI, Depends

from app.routes.chat import router as chat_router
from app.routes.statement import router as statement_router
from app.routes.analysis import router as analysis_router

from app.core.security import verify_api_key
from app.core.config import settings


# Fail startup if the API key is not configured
_ = settings.api_key


app = FastAPI(
    title="FinLens AI",
    description="Agentic Bank Statement Intelligence",
    version="0.1.0"
)


# Common authentication dependency
protected_dependencies = [Depends(verify_api_key)]


# Register protected routers
app.include_router(
    statement_router,
    dependencies=protected_dependencies
)

app.include_router(
    analysis_router,
    dependencies=protected_dependencies
)

app.include_router(
    chat_router,
    dependencies=protected_dependencies
)


# Public health endpoint
@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "FinLens AI"
    }
