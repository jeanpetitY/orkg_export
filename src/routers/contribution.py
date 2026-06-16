import json
from pathlib import Path

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import FileResponse

from src.helper.client import ORKGClient


router = APIRouter(prefix="/contribution", tags=["Contribution"])
DATA_DIR = Path("data")


@router.get("/paper/{paper_id}")
async def get_paper_contributions(paper_id: str) -> dict:
    client = ORKGClient()
    try:
        return client.get_paper_contributions(paper_id)
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc


@router.get("/paper/{paper_id}/export")
async def export_paper_contributions(paper_id: str) -> FileResponse:
    client = ORKGClient()
    try:
        export_data = client.export_paper_contributions(paper_id)
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc

    DATA_DIR.mkdir(exist_ok=True)
    file_name = f"paper_{paper_id}_contributions.json"
    file_path = DATA_DIR / file_name
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(export_data, file, ensure_ascii=False, indent=2)

    return FileResponse(file_path, media_type="application/json", filename=file_name)
