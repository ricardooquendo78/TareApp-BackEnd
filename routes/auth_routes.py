from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from database.database import get_session
from models.auth_models import User, PasswordResetToken
from schemas.auth_schemas import UserCreate, UserLogin, Token, PasswordResetRequest, PasswordResetConfirm
from utils.auth_utils import get_password_hash, verify_password, create_access_token, verify_token, send_email
import secrets
from datetime import datetime, timedelta

router = APIRouter()

@router.post("/register", response_model=Token)
def register(user: UserCreate, session: Session = Depends(get_session)):
    # Verificar si el usuario ya existe
    existing_user = session.exec(select(User).where(User.email == user.email)).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El email ya está registrado"
        )
    
    # Crear nuevo usuario
    hashed_password = get_password_hash(user.password)
    db_user = User(
        email=user.email,
        hashed_password=hashed_password,
        full_name=user.full_name,
        is_active=True  # Activamos automáticamente para testing
    )
    
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    
    # Crear token de acceso
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/login", response_model=Token)
def login(user: UserLogin, session: Session = Depends(get_session)):
    db_user = session.exec(select(User).where(User.email == user.email)).first()
    if not db_user or not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas"
        )
    
    if not db_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Cuenta no activada"
        )
    
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/forgot-password")
def forgot_password(request: PasswordResetRequest, session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.email == request.email)).first()
    if user:
        # Crear token de recuperación
        token = secrets.token_urlsafe(32)
        expires_at = datetime.now() + timedelta(hours=1)
        
        reset_token = PasswordResetToken(
            email=request.email,
            token=token,
            expires_at=expires_at
        )
        
        session.add(reset_token)
        session.commit()
        
        # Enviar email (simulado)
        reset_url = f"http://localhost:8000/auth/reset-password?token={token}"
        print(f"Email de recuperación enviado a {request.email}: {reset_url}")
    
    return {"message": "Si el email existe, se ha enviado un enlace de recuperación"}

@router.post("/reset-password")
def reset_password(confirm: PasswordResetConfirm, session: Session = Depends(get_session)):
    reset_token = session.exec(
        select(PasswordResetToken).where(
            PasswordResetToken.token == confirm.token,
            PasswordResetToken.expires_at > datetime.now()
        )
    ).first()
    
    if not reset_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Token inválido o expirado"
        )
    
    user = session.exec(select(User).where(User.email == reset_token.email)).first()
    if user:
        user.hashed_password = get_password_hash(confirm.new_password)
        session.add(user)
    
    # Eliminar token usado
    session.delete(reset_token)
    session.commit()
    
    return {"message": "Contraseña actualizada correctamente"}