
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File

from app.services.pdf_processor import extract_text_from_pdf
from app.services.text_chunker import split_text_into_chunks
from app.services.embedding_service import generate_embedding
from app.services.vector_store import store_embeddings
from pydantic import BaseModel
from bson import ObjectId
from app.services.vector_store import search_similar_chunks
from app.services.llm_service import generate_answer

from app.auth import get_current_user
from app.database import documents_collection

from datetime import datetime, timezone
import os
import uuid
import shutil


router = APIRouter()

class QuestionRequest(BaseModel):
    question: str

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

    extracted_text = extract_text_from_pdf(file_path)

    chunks = split_text_into_chunks(extracted_text)

    embeddings = [
        generate_embedding(chunk)
        for chunk in chunks
    ]

    document_data = {
        "original_filename": file.filename,
        "stored_filename": unique_filename,
        "file_path": file_path,
        "content_type": file.content_type,
        "uploaded_by": current_user["email"],
        "uploaded_at": datetime.now(timezone.utc),
        "extracted_text": extracted_text,
        "chunks": chunks
    }

    result = documents_collection.insert_one(document_data)

    store_embeddings(
        document_id=str(result.inserted_id),
        chunks=chunks,
        embeddings=embeddings
    )

    return {
        "message": "PDF uploaded and processed successfully",
        "original_filename": file.filename,
        "stored_filename": unique_filename,
        "file_path": file_path,
        "total_chunks": len(chunks)
    }

@router.post("/documents/{document_id}/ask")
def ask_question(
    document_id: str,
    request: QuestionRequest,
    current_user: dict = Depends(get_current_user)
):
    if not ObjectId.is_valid(document_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid document ID"
        )

    document = documents_collection.find_one({
        "_id": ObjectId(document_id),
        "uploaded_by": current_user["email"]
    })

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    query_embedding = generate_embedding(request.question)

    results = search_similar_chunks(
        query_embedding=query_embedding,
        document_id=document_id,
        n_results=3
    )

    context = "\n\n".join(results["documents"][0])

    answer = generate_answer(
        question=request.question,
        context=context
    )

    return {
        "document_id": document_id,
        "question": request.question,
        "answer": answer
    }