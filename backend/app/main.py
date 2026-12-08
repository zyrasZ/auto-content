"""FastAPI application entrypoint."""

from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.v1 import brand_kits, demo, facebook, health, image_tools, projects, variants
from app.core.config import get_settings
from app.core.database import Base, engine
from app.core.errors import register_exception_handlers
import app.models  # noqa: F401


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings = get_settings()
    if settings.auto_create_tables:
        Base.metadata.create_all(bind=engine)
    if not settings.r2_configured:
        settings.media_root_path.mkdir(parents=True, exist_ok=True)
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "X-Demo-Session", "Authorization"],
        expose_headers=["X-Demo-Session"],
    )

    register_exception_handlers(app)

    v1 = APIRouter(prefix=settings.api_v1_prefix)
    v1.include_router(health.router)
    v1.include_router(demo.router)
    v1.include_router(brand_kits.router)
    v1.include_router(projects.router)
    v1.include_router(variants.router)
    v1.include_router(facebook.router)
    v1.include_router(image_tools.router)
    app.include_router(v1)

    if not settings.r2_configured:
        settings.media_root_path.mkdir(parents=True, exist_ok=True)
        app.mount("/media", StaticFiles(directory=str(settings.media_root_path)), name="media")

    return app


app = create_app()
