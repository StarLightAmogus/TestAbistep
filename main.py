from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, Field
from typing import List

app = FastAPI(title="User Balance Service")

class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    balance: float = Field(..., ge=0)


class User(UserCreate):
    id: int


class TransferRequest(BaseModel):
    from_user_id: int
    to_user_id: int
    amount: float = Field(..., gt=0)


users: List[User] = []
user_id_counter = 1



@app.post("/users", response_model=User)
def create_user(user_data: UserCreate):
    global user_id_counter

    # Проверка уникальности email
    if any(u.email == user_data.email for u in users):
        raise HTTPException(status_code=400, detail="Email already exists")

    new_user = User(id=user_id_counter, **user_data.dict())
    users.append(new_user)
    user_id_counter += 1
    return new_user


@app.get("/users", response_model=List[User])
def get_users():
    return users


@app.post("/transfer")
def make_transfer(req: TransferRequest):
    from_user = next((u for u in users if u.id == req.from_user_id), None)
    to_user = next((u for u in users if u.id == req.to_user_id), None)

    if not from_user or not to_user:
        raise HTTPException(status_code=404, detail="User not found")

    if from_user.id == to_user.id:
        raise HTTPException(status_code=400, detail="Cannot transfer to yourself")

    if from_user.balance < req.amount:
        raise HTTPException(status_code=400, detail="Insufficient funds")

    from_user.balance -= req.amount
    to_user.balance += req.amount

    return {"message": "Transfer successful"}
