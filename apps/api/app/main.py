import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.concurrency import run_in_threadpool

from app.api.dependencies import warm_intent_embeddings
from app.api.routes.auth import router as auth_router
from app.api.routes.chat import router as chat_router
from app.api.routes.favourites import router as favourites_router
from app.api.routes.preferences import router as preferences_router
from app.api.routes.reviews import router as reviews_router
from app.api.routes.vendors import router as vendors_router
from app.core.config import settings


logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    await run_in_threadpool(warm_intent_embeddings)
    yield

app = FastAPI(
    title="NTUmmy API",
    version="0.1.0",
    lifespan=lifespan,
)

# The SPA is served from a different origin than the API in deployment, so
# browsers need CORS. Auth uses the Authorization header (not cookies), which
# is why credentials are disabled and "*" is safe.
_cors_origins = [
    origin.strip()
    for origin in settings.cors_origins.split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins or ["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)
app.include_router(auth_router)
app.include_router(favourites_router)
app.include_router(preferences_router)
app.include_router(reviews_router)
app.include_router(vendors_router)
