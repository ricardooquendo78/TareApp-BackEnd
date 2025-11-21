from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select, func
from database.database import get_session
from models.auth_models import User
from models.household_model import Household, HouseholdInvitation
from schemas.household_schema import HouseholdCreate, HouseholdResponse, HouseholdUpdate, InvitationResponse
from utils.auth_utils import get_current_user
import secrets
from datetime import datetime, timedelta

router = APIRouter()

@router.post("/", response_model=HouseholdResponse)
def create_household(
    household: HouseholdCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    # Generar código de invitación único
    invitation_code = secrets.token_urlsafe(8)
    
    db_household = Household(
        name=household.name,
        description=household.description,
        invitation_code=invitation_code,
        created_by=current_user.id
    )
    
    session.add(db_household)
    session.commit()
    session.refresh(db_household)
    
    # Asignar el usuario al hogar creado
    current_user.household_id = db_household.id
    session.add(current_user)
    session.commit()
    session.refresh(db_household)
    
    # Calcular member_count
    member_count = session.exec(
        select(func.count(User.id)).where(User.household_id == db_household.id)
    ).first() or 0
    
    # Crear respuesta con member_count
    response = HouseholdResponse(
        id=db_household.id,
        name=db_household.name,
        description=db_household.description,
        invitation_code=db_household.invitation_code,
        created_by=db_household.created_by,
        created_at=db_household.created_at,
        member_count=member_count
    )
    
    return response

@router.get("/{household_id}", response_model=HouseholdResponse)
def get_household(
    household_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    household = session.get(Household, household_id)
    if not household:
        raise HTTPException(status_code=404, detail="Hogar no encontrado")
    
    # Verificar que el usuario pertenece al hogar
    if current_user.household_id != household_id and not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="No tienes acceso a este hogar")
    
    # Calcular member_count en tiempo real
    member_count = session.exec(
        select(func.count(User.id)).where(User.household_id == household_id)
    ).first() or 0
    
    # Crear respuesta con member_count actualizado
    response = HouseholdResponse(
        id=household.id,
        name=household.name,
        description=household.description,
        invitation_code=household.invitation_code,
        created_by=household.created_by,
        created_at=household.created_at,
        member_count=member_count
    )
    
    return response

@router.put("/{household_id}", response_model=HouseholdResponse)
def update_household(
    household_id: int,
    household_update: HouseholdUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    household = session.get(Household, household_id)
    if not household:
        raise HTTPException(status_code=404, detail="Hogar no encontrado")
    
    # Verificar que el usuario es el creador del hogar o superusuario
    if household.created_by != current_user.id and not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="No tienes permisos para editar este hogar")
    
    if household_update.name:
        household.name = household_update.name
    if household_update.description is not None:
        household.description = household_update.description
    
    session.add(household)
    session.commit()
    session.refresh(household)
    
    # Calcular member_count actualizado
    member_count = session.exec(
        select(func.count(User.id)).where(User.household_id == household_id)
    ).first() or 0
    
    response = HouseholdResponse(
        id=household.id,
        name=household.name,
        description=household.description,
        invitation_code=household.invitation_code,
        created_by=household.created_by,
        created_at=household.created_at,
        member_count=member_count
    )
    
    return response

@router.post("/{household_id}/invite", response_model=InvitationResponse)
def generate_invitation(
    household_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    household = session.get(Household, household_id)
    if not household:
        raise HTTPException(status_code=404, detail="Hogar no encontrado")
    
    # Verificar que el usuario es el creador del hogar
    if household.created_by != current_user.id and not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="No tienes permisos para invitar miembros")
    
    return {
        "invitation_code": household.invitation_code,
        "invitation_url": f"http://localhost:8000/households/join/{household.invitation_code}"
    }

@router.post("/join/{invitation_code}", response_model=HouseholdResponse)
def join_household(
    invitation_code: str,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    household = session.exec(select(Household).where(Household.invitation_code == invitation_code)).first()
    if not household:
        raise HTTPException(status_code=404, detail="Código de invitación inválido")
    
    # Unir usuario al hogar
    current_user.household_id = household.id
    session.add(current_user)
    session.commit()
    
    # Calcular member_count actualizado
    member_count = session.exec(
        select(func.count(User.id)).where(User.household_id == household.id)
    ).first() or 0
    
    # Crear respuesta con member_count actualizado
    response = HouseholdResponse(
        id=household.id,
        name=household.name,
        description=household.description,
        invitation_code=household.invitation_code,
        created_by=household.created_by,
        created_at=household.created_at,
        member_count=member_count
    )
    
    return response

@router.delete("/{household_id}/members/{user_id}")
def remove_member(
    household_id: int,
    user_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    household = session.get(Household, household_id)
    if not household:
        raise HTTPException(status_code=404, detail="Hogar no encontrado")
    
    # Verificar permisos
    if household.created_by != current_user.id and not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="No tienes permisos para eliminar miembros")
    
    user_to_remove = session.get(User, user_id)
    if not user_to_remove or user_to_remove.household_id != household_id:
        raise HTTPException(status_code=404, detail="Usuario no encontrado en este hogar")
    
    user_to_remove.household_id = None
    session.add(user_to_remove)
    session.commit()
    
    return {"message": "Miembro eliminado del hogar"}