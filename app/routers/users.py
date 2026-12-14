from fastapi import APIRouter, status
from pydantic import BaseModel, Field

from app.database import users_collection
from app.security import hash_password


router = APIRouter()


class User(BaseModel):
    username: str = Field(min_length=3, max_length=20)
    email: str
    password: str = Field(min_length=8)
    age: int | None = None


class UserResponse(BaseModel):
    username: str
    email: str
    age: int | None = None


@router.post(
    "/users",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def create_user(user: User):
    user_data = user.model_dump()
    user_data["password"] = hash_password(user.password)

    users_collection.insert_one(user_data)

    return UserResponse(**user.model_dump())