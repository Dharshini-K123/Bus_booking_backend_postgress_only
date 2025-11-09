from datetime import datetime, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Response, Request,Query
from sqlalchemy.orm import Session
from app.dependencies import get_db
from app.crud import user_crud
from app.models.models import TokenDB, User
from app.schemas.user import PasswordChange, UserCreate, UserLogin, UserRead, Token, UserUpdate
from app.utils.jwt import create_access_token, create_refresh_token, verify_refresh_token
from app.utils.jwtbearer import get_current_user, get_current_admin_user
from app.config import settings
from fastapi.security import OAuth2PasswordRequestForm
router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/signup", response_model=UserRead)
def signup(user_data: UserCreate, db: Session = Depends(get_db)):
    user, error = user_crud.create_user(db, user_data)
    if error:
        raise HTTPException(status_code=400, detail=error)
    return user



@router.post("/login", response_model=Token)
def login(response: Response, db: Session = Depends(get_db),form_data: OAuth2PasswordRequestForm=Depends() ):

    user, error = user_crud.login_user(db, form_data.username, form_data.password)

    if error:
        raise HTTPException(status_code=401, detail=error)
    
    access_token = create_access_token({"sub": str(user.id)})
    refresh_token = create_refresh_token({"sub": str(user.id)})
    expires_at = datetime.utcnow() + timedelta(days=settings.jwt_refresh_secret_key_expiration_days)
    existing = db.query(TokenDB).filter(TokenDB.user_id == user.id, TokenDB.refresh_token == refresh_token, TokenDB.expires_at > datetime.utcnow(), TokenDB.is_revoked == False).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Refresh token collision, try again")
    
    db_token = TokenDB(user_id=user.id, refresh_token=refresh_token, expires_at=expires_at)
    db.add(db_token)
    db.commit()

    max_age_access = int(timedelta(minutes=settings.jwt_expiration_minutes).total_seconds())
    max_age_refresh = int(timedelta(days=settings.jwt_refresh_secret_key_expiration_days).total_seconds())

    response.set_cookie("access_token", access_token, httponly=True, secure=False, samesite="lax", max_age=max_age_access)
    response.set_cookie("refresh_token", refresh_token, httponly=True, secure=False, samesite="lax", max_age=max_age_refresh)

    return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer", "user": user}

@router.get("/me", response_model=UserRead)
def get_current_user_info(current_user: User = Depends(get_current_user)):
    return current_user


@router.post("/refresh")
def refresh(request: Request, response: Response, db: Session = Depends(get_db)):
    


    refresh_token = request.cookies.get("refresh_token")

    if not refresh_token:
        raise HTTPException(status_code=401, detail="Refresh token missing")
    
    payload = verify_refresh_token(refresh_token)

    if not payload:
        raise HTTPException(status_code=403, detail="Invalid or expired refresh token")
    
    db_token = db.query(TokenDB).filter(TokenDB.refresh_token == refresh_token, TokenDB.is_revoked == False).first()

    if not db_token or db_token.expires_at < datetime.utcnow():
        raise HTTPException(status_code=403, detail="Token revoked or invalid")
    
    user_id = payload.get("sub")
    access_token = create_access_token({"sub": str(user_id)})
    max_age_access = int(timedelta(minutes=15).total_seconds())

    response.set_cookie("access_token", access_token, httponly=True, secure=False, samesite="lax", max_age=max_age_access)

    return {"access_token": access_token, "token_type": "bearer"}




@router.post("/logout")
def logout(request: Request, response: Response, db: Session = Depends(get_db) , current_user: User = Depends(get_current_user)):

    user, error = user_crud.logout_user(db,current_user.id)
    refresh_token = request.cookies.get("refresh_token")

    if refresh_token:
        db_token = db.query(TokenDB).filter(TokenDB.refresh_token == refresh_token).first()
        
        if db_token:
            db_token.is_revoked = True
            db.commit()

    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")

    return {"message": "Logged out successfully"}



@router.put("/profile", response_model=UserRead)
def update_profile(user_data: UserUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user, error = user_crud.update_user_profile(db, current_user.id, username=user_data.username, email=user_data.email, mobile_number=user_data.mobile_number)
    if error:
        raise HTTPException(status_code=400, detail=error)
    return user



@router.put("/change-password", response_model=UserRead)
def change_password(password_data: PasswordChange, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user, error = user_crud.update_user_password(db, current_user.id, password_data.current_password, password_data.new_password)
    if error:
        raise HTTPException(status_code=400, detail=error)
    return user



@router.get("/search", response_model=List[UserRead])
def search_users_endpoint(
    username: Optional[str] = Query(None, description="Search by username"),
    email: Optional[str] = Query(None, description="Search by email"),
    mobile_number: Optional[str] = Query(None, description="Search by mobile number"),
    role_name: Optional[str] = Query(None, description="Search by role name"),
    status:Optional[str]=Query(None,description="search by status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    users = user_crud.search_users(db, username, email, mobile_number, role_name,status)

    if not users:
        raise HTTPException(status_code=404, detail="No users found for the given criteria")

    return users


@router.delete("/deactivate", response_model=UserRead)
def deactivate_user(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user, error = user_crud.deactivate_user(db, current_user.id)
    if error:
        raise HTTPException(status_code=404, detail=error)
    return user


@router.post("/admin/create-admin", response_model=UserRead)
def create_admin_user(user_data: UserCreate, current_user: User = Depends(get_current_admin_user), db: Session = Depends(get_db)):
    user_data.role_id = 2
    user, error = user_crud.create_user(db, user_data)
    if error:
        raise HTTPException(status_code=400, detail=error)
    return user



@router.get("/admin/all", response_model=list[UserRead])
def get_all_users_admin(current_user: User = Depends(get_current_admin_user), db: Session = Depends(get_db)):
    return user_crud.get_all_users(db)



@router.get("/admin/role/{role_id}", response_model=list[UserRead])
def get_users_by_role_admin(role_id: int, current_user: User = Depends(get_current_admin_user), db: Session = Depends(get_db)):
    return user_crud.get_users_by_role(db, role_id)





