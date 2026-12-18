
from pydantic import BaseModel, EmailStr, Field

#Registration input validate karega
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

#Login credentials validate karega
class LoginRequest(BaseModel):
    email: EmailStr
    password: str

#User ki safe details return karega
class UserResponse(BaseModel):
    id: int
    email: EmailStr

#JWT access token return karega
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
