from sqlalchemy.orm import Session
from app.models.models import Role
from app.schemas.role import RoleCreate

# Create a new role
def create_role(db: Session, role: RoleCreate):
    db_role = Role(role_name=role.role_name)
    db.add(db_role)
    db.commit()
    db.refresh(db_role)
    return db_role

# Get all roles
def get_roles(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Role).offset(skip).limit(limit).all()

# Get role by ID
def get_role(db: Session, id: int):
    return db.query(Role).filter(Role.id == role_id).first()

# Update role
def update_role(db: Session, id: int, role_name: str):
    db_role = db.query(Role).filter(Role.id == id).first()
    if db_role:
        db_role.role_name = role_name
        db.commit()
        db.refresh(db_role)
    return db_role

# Delete role
def delete_role(db: Session, id: int):
    db_role = db.query(Role).filter(Role.id == id).first()
    if db_role:
        db.delete(db_role)
        db.commit()
    return db_role
