from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from database.database import get_session
from models.auth_models import User
from schemas.user_schema import UserResponse, UserUpdate, PasswordChange
from utils.auth_utils import get_current_user, verify_password, get_password_hash

router = APIRouter()

@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: User = Depends(get_current_user)):
    return current_user

@router.put("/me", response_model=UserResponse)
def update_user_info(
    user_update: UserUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    if user_update.email and user_update.email != current_user.email:
        # Verificar si el nuevo email ya existe
        existing_user = session.exec(select(User).where(User.email == user_update.email)).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El email ya está en uso"
            )
        current_user.email = user_update.email
    
    if user_update.full_name:
        current_user.full_name = user_update.full_name
    
    session.add(current_user)
    session.commit()
    session.refresh(current_user)
    
    return current_user

@router.post("/change-password")
def change_password(
    password_change: PasswordChange,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    if not verify_password(password_change.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Contraseña actual incorrecta"
        )
    
    current_user.hashed_password = get_password_hash(password_change.new_password)
    session.add(current_user)
    session.commit()
    
    return {"message": "Contraseña actualizada correctamente"}