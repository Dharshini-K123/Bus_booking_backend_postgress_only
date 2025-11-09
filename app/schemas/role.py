from datetime import datetime
import re
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, constr, field_validator

# Base schema for Role
class RoleBase(BaseModel):
     role_name: str = Field(
        ...,
        min_length=3,
        max_length=50,
        description="Name of the role. Must be unique and descriptive."
    )
# Schema for creating a role
class RoleCreate(RoleBase):
    pass

# Schema for reading a role
class RoleRead(RoleBase):
    id: int
    role_name:str

    class Config:
        orm_mode = True