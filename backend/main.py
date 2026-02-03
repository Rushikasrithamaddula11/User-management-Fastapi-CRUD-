from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory database
users_db = []

# User model
class User(BaseModel):
    id: Optional[str] = None
    name: str = Field(min_length=1)
    email: str = Field(min_length=1)
    age: int = Field(gt=0)


# CREATE USER (with email uniqueness check)
@app.post("/add-user")
def add_user(user: User):

    # 🔒 Check if email already exists
    for existing_user in users_db:
        if existing_user.email.lower() == user.email.lower():
            raise HTTPException(
                status_code=400,
                detail="Email already exists"
            )

    user.id = str(uuid.uuid4())
    users_db.append(user)
    return {"message": "User added", "user": user}


# READ USERS
@app.get("/users", response_model=List[User])
def get_users():
    return users_db


# UPDATE USER (with email uniqueness check)
@app.put("/update-user/{user_id}")
def update_user(user_id: str, updated_user: User):

    for user in users_db:
        # 🔒 Prevent duplicate email (ignore same user)
        if (
            user.email.lower() == updated_user.email.lower()
            and user.id != user_id
        ):
            raise HTTPException(
                status_code=400,
                detail="Email already exists"
            )

    for index, user in enumerate(users_db):
        if user.id == user_id:
            updated_user.id = user_id
            users_db[index] = updated_user
            return {"message": "User updated"}

    raise HTTPException(status_code=404, detail="User not found")


# DELETE USER
@app.delete("/delete-user/{user_id}")
def delete_user(user_id: str):
    for user in users_db:
        if user.id == user_id:
            users_db.remove(user)
            return {"message": "User deleted"}
    raise HTTPException(status_code=404, detail="User not found")
