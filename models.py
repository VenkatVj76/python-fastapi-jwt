from pydantic import BaseModel

# --- Student Models ---
class Student(BaseModel):
    name: str
    age: int
    mobile: str
    email: str

class StudentUpdate(BaseModel):
    name: str | None = None
    age: int | None = None
    mobile: str | None = None
    email: str | None = None

# --- User Models ---
class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str

# JWT Token model
class Token(BaseModel):
    access_token: str
    token_type: str
