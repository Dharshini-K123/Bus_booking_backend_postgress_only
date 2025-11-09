from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.models import Role, User
from app.schemas.user import UserCreate
from app.utils.auth_utils import get_password_hash, verify_password


def create_user(db: Session, user_data: UserCreate):
    if db.query(User).filter(User.email == user_data.email).first():
        return None, "Email already registered"
    if db.query(User).filter(User.mobile_number == user_data.mobile_number).first():
        return None, "Mobile number already registered"

    hashed_password = get_password_hash(user_data.password)
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        mobile_number=user_data.mobile_number,
        password=hashed_password,
        role_id=user_data.role_id,
        status="inactive"
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user, None


def get_user_by_id(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()


def update_user_profile(db: Session, user_id: int, username: str = None, email: str = None, mobile_number: str = None):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return None, "User not found"


    if email and email != user.email:
        existing_user = db.query(User).filter(User.email == email, User.id != user_id).first()
        if existing_user:
            return None, "Email already registered"
        user.email = email

  
    if mobile_number and mobile_number != user.mobile_number:
        existing_user = db.query(User).filter(User.mobile_number == mobile_number, User.id != user_id).first()
        if existing_user:
            return None, "Mobile number already registered"
        user.mobile_number = mobile_number

    db.commit()
    db.refresh(user)
    return user, None


def update_user_password(db: Session, user_id: int, current_password: str, new_password: str):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return None, "User not found"
    

    if not verify_password(current_password, user.password):
        return None, "Current password is incorrect"

    user.password = get_password_hash(new_password)
    db.commit()
    db.refresh(user)
    return user, None


def reset_user_password(db: Session, user_id: int, new_password: str):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return None, "User not found"
    
    user.password = get_password_hash(new_password)
    db.commit()
    db.refresh(user)
    return user, None


def login_user(db: Session, email: str, password: str):
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(password, user.password):
        return None, "Invalid credentials"
    
    if user.status == "deactivated":
        return None, "Account is deactivated"

    user.status = "active"
    db.commit()
    db.refresh(user)
    return user, None

def logout_user(db: Session, user_id: int):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return None, "User not found"
    user.status = "inactive"
    db.commit()
    db.refresh(user)
    return user, None

def deactivate_user(db: Session, user_id: int):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return None, "User not found"
    user.status = "deactivated"
    db.commit()
    db.refresh(user)
    return user, None


def get_users_by_role(db: Session, role_id: int):
    return db.query(User).filter(User.role_id == role_id).all()

def get_users_by_status(db: Session, status: str):
    return db.query(User).filter(User.status == status).all()

def get_all_users(db: Session):
    return db.query(User).all()


def update_user_role(db: Session, user_id: int, role_id: int):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return None, "User not found"
    user.role_id = role_id
    db.commit()
    db.refresh(user)
    return user, None


def search_users(
    db: Session,
    username: Optional[str] = None,
    email: Optional[str] = None,
    mobile_number: Optional[str] = None,
    role_name: Optional[str] = None,
    status:Optional[str]=None
) -> List[User]:
    query = db.query(User).join(Role, User.role_id == Role.id)

    if username:
        query = query.filter(User.username.ilike(f"%{username}%"))
    if email:
        query = query.filter(User.email.ilike(f"%{email}%"))
    if mobile_number:
        query = query.filter(User.mobile_number.ilike(f"%{mobile_number}%"))
    if role_name:
        query = query.filter(Role.role_name.ilike(f"%{role_name}%"))
    if status:
        query=query.filter(User.status.ilike(f"%{status}%"))
    return query.all()