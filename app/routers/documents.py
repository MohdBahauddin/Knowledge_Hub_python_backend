
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File

from app.auth import get_current_user
from app.database import documents_collection

from datetime import datetime, timezone
import os
import uuid
import shutil


router = APIRouter()

UPLOAD_DIR = "storage/documents"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.get("/documents/{document_id}")
def get_document(document_id: int):
    return {
        "document_id": document_id,
        "message": "Document received successfully"
    }


@router.get("/search")
def search_document(category: str):
    return {
        "category": category,
        "message": "Document filtered successfully"
    }


@router.post("/documents/upload")
def upload_document(
    file: UploadFile = File(),
    current_user: dict = Depends(get_current_user)
):
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    unique_filename = f"{uuid.uuid4()}.pdf"

    file_path = os.path.join(
        UPLOAD_DIR,
        unique_filename
    )

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    document_data = {
        "original_filename": file.filename,
        "stored_filename": unique_filename,
        "file_path": file_path,
        "content_type": file.content_type,
        "uploaded_by": current_user["email"],
        "uploaded_at": datetime.now(timezone.utc)
    }

    documents_collection.insert_one(document_data)

    return {
        "message": "PDF uploaded successfully",
        "original_filename": file.filename,
        "stored_filename": unique_filename,
        "file_path": file_path
    }
