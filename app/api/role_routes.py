from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.crud import role_crud
from app.schemas import role
from app.database import SessionLocal
from app.dependencies import get_db
router = APIRouter(prefix="/roles", tags=["Roles"])




# Create Role
@router.post("/", response_model=role.RoleRead)
def create_new_role(role: role.RoleCreate, db: Session = Depends(get_db)):
    return role_crud.create_role(db, role)


# Get all Roles
@router.get("/", response_model=List[role.RoleRead])
def read_roles(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return role_crud.get_roles(db, skip=skip, limit=limit)


# Get Role by ID
@router.get("/{role_id}", response_model=role.RoleRead)
def read_role(role_id: int, db: Session = Depends(get_db)):
    db_role = role_crud.get_role(db, role_id)
    if not db_role:
        raise HTTPException(status_code=404, detail="Role not found")
    return db_role


# Update Role
@router.put("/{role_id}", response_model=role.RoleRead)
def update_existing_role(role_id: int, role: role.RoleCreate, db: Session = Depends(get_db)):
    db_role = role_crud.update_role(db, role_id, role.role_name)
    if not db_role:
        raise HTTPException(status_code=404, detail="Role not found")
    return db_role


# Delete Role
@router.delete("/{role_id}", response_model=role.RoleRead)
def delete_existing_role(role_id: int, db: Session = Depends(get_db)):
    db_role = role_crud.delete_role(db, role_id)
    if not db_role:
        raise HTTPException(status_code=404, detail="Role not found")
    return db_role
