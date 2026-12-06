from fastapi import FastAPI
from app.routes.chat import router as chat_router
from app.routes.statement import router as statement_router
from app.routes.analysis import router as analysis_router


app = FastAPI(
    title="FinLens AI",
    description="Agentic Bank Statement Intelligence",
    version="0.1.0"
)

app.include_router(chat_router)
app.include_router(statement_router)
app.include_router(analysis_router)


@app.get("/health")
def health():

    return {
        "status": "healthy",
        "service": "FinLens AI"
    }