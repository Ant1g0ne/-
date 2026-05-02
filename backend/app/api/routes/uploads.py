from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.file_service import parse_uploaded_file, save_uploaded_file

router = APIRouter()

UPLOAD_DIR = Path("uploads")


@router.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    content = await file.read()

    try:
        save_path = save_uploaded_file(
            content=content,
            filename=file.filename,
            upload_dir=UPLOAD_DIR
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    file_info = parse_uploaded_file(
        save_path=save_path,
        file_size_bytes=len(content)
    )

    return file_info
