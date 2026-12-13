from urllib import request

from fastapi import FastAPI, status, HTTPException, Depends
from app.security import hash_password, verify_password
from pydantic import BaseModel, Field
from app.auth import get_current_user
from app.database import users_collection
from app.security import hash_password
from app.auth import create_access_token


app = FastAPI(
    title="KnowledgeHub",
    description="AI-Powered Document Intelligence Platform",
    version="1.0.0"
)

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

    return user
    # return{
    #     "message": "User created successfully",
    #     "username": user.username,
    #     "email": user.email
    # }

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