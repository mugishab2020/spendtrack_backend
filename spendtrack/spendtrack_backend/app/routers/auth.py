from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token, verify_token
from app.core.responses import success_response
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.refresh_token import RefreshToken
from app.schemas.auth import RegisterRequest, LoginRequest, SocialLoginRequest, TokenResponse, RefreshRequest

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register")
async def register(data: RegisterRequest, db: Session = Depends(get_db)):
    """Register a new user and return JWT tokens."""
    
    # Check if email already exists
    existing_user = db.query(User).filter(User.email == data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Check if username already exists
    if data.username:
        existing_username = db.query(User).filter(User.username == data.username).first()
        if existing_username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )
    
    # Create new user
    user = User(
        username=data.username,
        email=data.email,
        full_name=data.username,  # Use username as full_name initially
        phone_number=data.phone_number,
        password_hash=hash_password(data.password)
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # Generate tokens
    access_token = create_access_token(data={"sub": str(user.id)})
    refresh_token = create_refresh_token(data={"sub": str(user.id)})
    
    # Store refresh token
    db_refresh_token = RefreshToken(
        user_id=user.id,
        token=refresh_token,
        expires_at=datetime.utcnow() + timedelta(days=30)
    )
    db.add(db_refresh_token)
    db.commit()
    
    return success_response({
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": 3600,
        "user": {
            "id": str(user.id),
            "username": user.username or "",
            "email": user.email,
            "phone_number": user.phone_number or "",
            "full_name": user.full_name
        }
    })


@router.post("/login")
async def login(data: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate user and return JWT tokens."""
    
    # Find user by email
    user = db.query(User).filter(User.email == data.email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid login credentials or session expired"
        )
    
    # Verify password
    if not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid login credentials or session expired"
        )
    
    # Generate tokens
    access_token = create_access_token(data={"sub": str(user.id)})
    refresh_token = create_refresh_token(data={"sub": str(user.id)})
    
    # Store refresh token
    db_refresh_token = RefreshToken(
        user_id=user.id,
        token=refresh_token,
        expires_at=datetime.utcnow() + timedelta(days=30)
    )
    db.add(db_refresh_token)
    db.commit()
    
    return success_response({
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": 3600,
        "user": {
            "id": str(user.id),
            "username": user.username or "",
            "email": user.email,
            "phone_number": user.phone_number or "",
            "full_name": user.full_name
        }
    })


@router.post("/social-login")
async def social_login(data: SocialLoginRequest, db: Session = Depends(get_db)):
    """Authenticate via Google/Apple and return JWT tokens."""
    
    # Determine which social ID field to use
    social_id_field = "google_id" if data.provider == "google" else "apple_id"
    
    # Check if user exists with social_id
    user = None
    if data.provider == "google":
        user = db.query(User).filter(User.google_id == data.social_id).first()
    elif data.provider == "apple":
        user = db.query(User).filter(User.apple_id == data.social_id).first()
    
    # If not found, check by email
    if not user:
        user = db.query(User).filter(User.email == data.email).first()
    
    # Create new user if doesn't exist
    if not user:
        user_data = {
            "email": data.email,
            "full_name": data.full_name,
            "password_hash": "",  # No password for social login
        }
        if data.provider == "google":
            user_data["google_id"] = data.social_id
        elif data.provider == "apple":
            user_data["apple_id"] = data.social_id
            
        user = User(**user_data)
        db.add(user)
        db.commit()
        db.refresh(user)
    else:
        # Update social info if user exists but didn't have it
        if data.provider == "google" and not user.google_id:
            user.google_id = data.social_id
            db.commit()
        elif data.provider == "apple" and not user.apple_id:
            user.apple_id = data.social_id
            db.commit()
    
    # Generate tokens
    access_token = create_access_token(data={"sub": str(user.id)})
    refresh_token = create_refresh_token(data={"sub": str(user.id)})
    
    # Store refresh token
    db_refresh_token = RefreshToken(
        user_id=user.id,
        token=refresh_token,
        expires_at=datetime.utcnow() + timedelta(days=30)
    )
    db.add(db_refresh_token)
    db.commit()
    
    return success_response({
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": 3600
    })


@router.post("/refresh")
async def refresh_token_endpoint(data: RefreshRequest, db: Session = Depends(get_db)):
    """Refresh access token using refresh token."""
    
    # Verify refresh token
    payload = verify_token(data.refresh_token, token_type="refresh")
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    # Check if refresh token exists in database and is not revoked
    db_token = db.query(RefreshToken).filter(
        RefreshToken.token == data.refresh_token,
        RefreshToken.revoked == False
    ).first()
    
    if not db_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or revoked refresh token"
        )
    
    # Check if token is expired
    if db_token.expires_at < datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token expired"
        )
    
    # Generate new access token
    user_id = payload.get("sub")
    access_token = create_access_token(data={"sub": user_id})
    
    return success_response({
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": 3600
    })


@router.post("/logout")
async def logout(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Logout and revoke all refresh tokens for the user."""
    
    # Revoke all refresh tokens for this user
    db.query(RefreshToken).filter(
        RefreshToken.user_id == current_user.id,
        RefreshToken.revoked == False
    ).update({"revoked": True})
    
    db.commit()
    
    return success_response({"message": "Successfully logged out"})
