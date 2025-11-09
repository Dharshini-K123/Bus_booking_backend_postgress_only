from datetime import datetime
from fastapi import Depends, HTTPException, status, Security, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from app.dependencies import get_db
from app.models.models import TokenDB, User
from app.utils.jwt import verify_access_token,oauth2_scheme

security = HTTPBearer()






def get_current_user(db: Session = Depends(get_db),token:str=Depends(oauth2_scheme)) -> User:
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

    payload = verify_access_token(token)

    if not payload:
       
        db_token = db.query(TokenDB).filter(TokenDB.refresh_token == token).first()
        if db_token:
            db.delete(db_token)
            db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")

    user_id = payload.get("sub")

    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")

    user = db.query(User).filter(User.id == int(user_id)).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

    if user.status == "deactivated":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account is deactivated")


    db.query(TokenDB).filter(TokenDB.expires_at < datetime.utcnow()).delete()
    db.commit()

    return user


def get_current_admin_user(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role_id != 2:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
    return current_user