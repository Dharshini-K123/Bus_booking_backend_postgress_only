from datetime import datetime
import re
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator, constr

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    mobile_number: str
    role_id: int = Field(default=1)  # Default to user role

    @field_validator("email")
    def validate_email(cls, v):
        if not re.match(r"^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$", v):
            raise ValueError("Email must be lowercase and valid format")
        return v.lower()

    @field_validator("mobile_number")
    def validate_mobile(cls, v):
        if not re.match(r"^\d{10}$", v):
            raise ValueError("Mobile number must be exactly 10 digits")
        return v

class UserCreate(UserBase):
    password: constr(min_length=8, max_length=72)

    @field_validator("password")
    def validate_password(cls, v):
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least one digit")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", v):
            raise ValueError("Password must contain at least one special character")
        return v

class UserLogin(BaseModel):
    email: EmailStr
    password: constr(min_length=8, max_length=72)

class UserRead(UserBase):
    id: int
    id: int
    username: str
    email: str
    mobile_number: str
    role_id:int
    status: str
    created_at: Optional[datetime]
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    refresh_token:str
    token_type: str
    user: UserRead

class TokenData(BaseModel):
    user_id: Optional[int] = None

class TokenCreate(BaseModel):
    user_id: int
    refresh_token: str
    expires_at: datetime
    is_revoked: bool = False

class TokenResponse(BaseModel):
    id: int
    user_id: int
    refresh_token: str
    expires_at: datetime
    is_revoked: bool

    class Config:
        orm_mode = True

class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    mobile_number: Optional[str] = None

    @field_validator("email")
    def validate_email(cls, v):
        if v and not re.match(r"^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$", v):
            raise ValueError("Email must be lowercase and valid format")
        return v.lower() if v else v

    @field_validator("mobile_number")
    def validate_mobile(cls, v):
        if v and not re.match(r"^\d{10}$", v):
            raise ValueError("Mobile number must be exactly 10 digits")
        return v

class PasswordChange(BaseModel):
    current_password: constr(min_length=8, max_length=72)
    new_password: constr(min_length=8, max_length=72)

    @field_validator("new_password")
    def validate_password(cls, v):
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least one digit")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", v):
            raise ValueError("Password must contain at least one special character")
        return v

class PasswordReset(BaseModel):
    new_password: constr(min_length=8, max_length=72)

    @field_validator("new_password")
    def validate_password(cls, v):
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least one digit")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", v):
            raise ValueError("Password must contain at least one special character")
        return v
class Request(BaseModel):
    id:int