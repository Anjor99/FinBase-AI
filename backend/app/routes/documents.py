from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.core.config import config

router = APIRouter(prefix="/api/documents", tags=["Documents"])


@router.get("/{document_name}")
async def get_document(document_name: str):
    # Only serve documents registered in our configuration.
    if document_name not in config.DOCUMENT_DOMAINS:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    pdf_path = config.DATA_DIR / "raw" / document_name

    if not pdf_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="PDF file not found.",
        )

    return FileResponse(
        path=pdf_path,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'inline; filename="{document_name}"'
        },
    )