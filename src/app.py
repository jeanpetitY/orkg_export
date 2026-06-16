import json
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from src.core import Settings
from src.routers import contribution


def get_application(settings: Settings) -> FastAPI:
    app = FastAPI(
        title=settings.server_name,
        description="API for downloading contributions from ORKG.",
        version=settings.server_version,
    )
    _configure_routers(app)
    _configure_cors_policy(app)
    _configure_staticfiles(app)
    _save_openapi_specification(app)
    return app


def _configure_routers(app: FastAPI) -> None:
    app.include_router(contribution.router)


def _configure_cors_policy(app: FastAPI) -> None:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


def _configure_staticfiles(app: FastAPI) -> None:
    Path("data").mkdir(exist_ok=True)
    app.mount("/data", StaticFiles(directory="data"), name="data")


def _save_openapi_specification(app: FastAPI) -> None:
    app_dir = os.path.dirname(os.path.realpath(__file__))
    _write_json(app.openapi(), os.path.join(app_dir, "..", "openapi.json"))


def _write_json(data, input_path: str) -> None:
    with open(input_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)
