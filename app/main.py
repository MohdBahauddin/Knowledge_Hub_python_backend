from fastapi import FastAPI, status, HTTPException, Depends, UploadFile, File
from app.security import hash_password, verify_password
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, Field
from app.auth import get_current_user
from app.database import users_collection
from app.auth import create_access_token
from app.database import documents_collection
from datetime import datetime, timezone
import os, uuid, shutil

from app.routers.auth import router as auth_router
from app.routers.users import router as users_router

app = FastAPI(
    title="KnowledgeHub",
    description="AI-Powered Document Intelligence Platform",
    version="1.0.0"
)
app.include_router(auth_router)
app.include_router(users_router)

UPLOAD_DIR = "storage/documents"
os.makedirs(UPLOAD_DIR, exist_ok=True)

class User(BaseModel):
    username: str = Field(min_length= 3, max_length=20)
    email: str
    password: str =  Field(min_length=8,)
    age: int | None = None

class user_response(BaseModel):
    username: str
    email: str
    age: int | None = None

class loginRequest(BaseModel):
    email: str
    password: str

@app.get("/")
def home():
    return {
        "message": "Welcome to KnowledgeHub",
        "status": "Running"
    }

@app.get("/health")
def health_check():
    return{
        "status": "healthy",
        "application": "KnowledgeHub"
    }

@app.get("/documents/{document_id}")
def get_document(document_id: int):
    return {
        "document_id": document_id,
        "message": "Document recived successfully"
    }

@app.get("/search")
def search_document(category:   str):
    return{
        "category": category,
        "message": "Document filtered successfully"
    }

@app.post(
    "/users",
    response_model=user_response,
    status_code= status.HTTP_201_CREATED
)
def create_user(user: User):
    user_data = user.model_dump()
    user_data["password"] = hash_password(user.password)
    result = users_collection.insert_one(user_data)

    return user_response(**user.model_dump())

@app.post("/login")
def login(credentials: loginRequest):
    user = users_collection.find_one({
        "email": credentials.email
    })
    if user is None:
        raise HTTPException(
        status_code = status.HTTP_401_UNAUTHORIZED,
        detail= "Invalid email or password"
        )
    if not verify_password(credentials.password, user["password"]):
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail= "Invalid email or password"
        )
    access_token = create_access_token({
        "sub": user["email"]
    })
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@app.get("/profile")
def get_profile(current_user: dict = Depends(get_current_user)):
    return {
        "message": "Authenticated successfully",
        "username": current_user["username"],
        "email": current_user["email"]
    }

@app.post("/token")
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends()
):
    user = users_collection.find_one({
        "email": form_data.username
    })
    if user is None:
        raise HTTPException(
            status_code = 401,
            detail= "Invalid email or password"
        )
    if not verify_password(form_data.password, user["password"]):
        raise HTTPException(
            status_code = 401,
            detail= "Invalid email or password"
        )
    access_token = create_access_token({
        "sub": user["email"]
    })
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@app.post("/documents/upload")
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