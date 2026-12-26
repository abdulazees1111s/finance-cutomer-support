from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routes.chat import router as chat_router
from app.services.vector_store import ensure_indexed


@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_indexed(force_reindex=False)
    yield


app = FastAPI(title="FinBase Customer Support Assistant", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)


@app.get("/")
def health():
    return {"message": "FinBase API is running"}