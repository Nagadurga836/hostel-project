from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import verify_password, create_access_token, create_refresh_token, verify_token
from app.models.user_clean import User
from app.config import settings

router = APIRouter()
security = HTTPBearer()


def get_current_user_from_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """Extract and verify user from JWT token"""
    try:
        token = credentials.credentials
        return verify_token(token)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )


# Supervisor Authentication - Supervisor-specific login, single hostel context, session management
@router.post("/supervisor/login")
async def supervisor_login(
    login_data: dict,
    db: Session = Depends(get_db)
):
    """Supervisor-specific login, single hostel context, session management"""
    
    email = login_data.get("email")
    password = login_data.get("password")
    
    if not email or not password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email and password are required"
        )
    
    # Find user by email
    user = db.query(User).filter(User.email == email).first()
    
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is deactivated"
        )
    
    # Verify user is a supervisor
    if user.user_type.value not in ["supervisor", "admin", "super_admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Supervisor access required"
        )
    
    # Create enhanced token with supervisor context - single hostel context
    token_data = {
        "sub": user.id,
        "email": user.email,
        "user_type": user.user_type.value,
        "hostel_id": user.hostel_id,
        "hostel_context": True,
        "supervisor_session": True
    }
    
    access_token = create_access_token(data=token_data)
    refresh_token = create_refresh_token(
        data={"sub": user.id, "email": user.email, "supervisor_session": True}
    )
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "user_type": user.user_type,
            "hostel_id": user.hostel_id,
            "is_active": user.is_active
        }
    }


@router.get("/me")
async def get_current_user(
    current_user: dict = Depends(get_current_user_from_token),
    db: Session = Depends(get_db)
):
    """Get current user profile"""
    
    user = db.query(User).filter(User.id == current_user["sub"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "user_type": user.user_type,
        "hostel_id": user.hostel_id,
        "is_active": user.is_active
    }