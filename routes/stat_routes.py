from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select, func
from database.database import get_session
from models.auth_models import User
from models.task_model import Task, TaskStatus
from models.stat_model import UserStats, HouseholdStats
from schemas.stat_schema import UserStatsResponse, HouseholdStatsResponse
from utils.auth_utils import get_current_user
from datetime import datetime

router = APIRouter()

@router.get("/user/{user_id}", response_model=UserStatsResponse)
def get_user_stats(
    user_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    # Verificar permisos
    if current_user.id != user_id and not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="No tienes acceso a estas estadísticas")
    
    # Calcular estadísticas
    total_tasks = session.exec(
        select(func.count(Task.id)).where(Task.assigned_to == user_id)
    ).first() or 0
    
    completed_tasks = session.exec(
        select(func.count(Task.id)).where(
            Task.assigned_to == user_id,
            Task.status == TaskStatus.COMPLETED
        )
    ).first() or 0
    
    pending_tasks = session.exec(
        select(func.count(Task.id)).where(
            Task.assigned_to == user_id,
            Task.status == TaskStatus.PENDING
        )
    ).first() or 0
    
    in_progress_tasks = session.exec(
        select(func.count(Task.id)).where(
            Task.assigned_to == user_id,
            Task.status == TaskStatus.IN_PROGRESS
        )
    ).first() or 0
    
    # 🔥 CORREGIDO: Tareas vencidas - cualquier estado pero con fecha pasada
    overdue_tasks = session.exec(
        select(func.count(Task.id)).where(
            Task.assigned_to == user_id,
            Task.due_date < datetime.now(),  # Fecha de vencimiento pasada
            Task.status != TaskStatus.COMPLETED  # Excepto las ya completadas
        )
    ).first() or 0
    
    completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
    
    print(f"📊 Estadísticas usuario {user_id}:")
    print(f"   Total: {total_tasks}")
    print(f"   Completadas: {completed_tasks}")
    print(f"   Pendientes: {pending_tasks}")
    print(f"   En progreso: {in_progress_tasks}")
    print(f"   Vencidas: {overdue_tasks}")
    print(f"   Tasa completación: {completion_rate}%")
    
    stats = UserStatsResponse(
        user_id=user_id,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        overdue_tasks=overdue_tasks,
        completion_rate=completion_rate,
        last_updated=datetime.now()
    )
    
    return stats

@router.get("/household/{household_id}", response_model=HouseholdStatsResponse)
def get_household_stats(
    household_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    # Verificar que el usuario pertenece al hogar
    if current_user.household_id != household_id and not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="No tienes acceso a estas estadísticas")
    
    # Calcular estadísticas del hogar
    total_tasks = session.exec(
        select(func.count(Task.id)).where(Task.household_id == household_id)
    ).first() or 0
    
    completed_tasks = session.exec(
        select(func.count(Task.id)).where(
            Task.household_id == household_id,
            Task.status == TaskStatus.COMPLETED
        )
    ).first() or 0
    
    pending_tasks = session.exec(
        select(func.count(Task.id)).where(
            Task.household_id == household_id,
            Task.status == TaskStatus.PENDING
        )
    ).first() or 0
    
    in_progress_tasks = session.exec(
        select(func.count(Task.id)).where(
            Task.household_id == household_id,
            Task.status == TaskStatus.IN_PROGRESS
        )
    ).first() or 0
    
    # 🔥 CORREGIDO: Tareas vencidas del hogar
    overdue_tasks = session.exec(
        select(func.count(Task.id)).where(
            Task.household_id == household_id,
            Task.due_date < datetime.now(),  # Fecha de vencimiento pasada
            Task.status != TaskStatus.COMPLETED  # Excepto las ya completadas
        )
    ).first() or 0
    
    total_members = session.exec(
        select(func.count(User.id)).where(User.household_id == household_id)
    ).first() or 0
    
    print(f"📊 Estadísticas hogar {household_id}:")
    print(f"   Total tareas: {total_tasks}")
    print(f"   Completadas: {completed_tasks}")
    print(f"   Pendientes: {pending_tasks}")
    print(f"   En progreso: {in_progress_tasks}")
    print(f"   Vencidas: {overdue_tasks}")
    print(f"   Miembros: {total_members}")
    
    stats = HouseholdStatsResponse(
        household_id=household_id,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        overdue_tasks=overdue_tasks,
        total_members=total_members,
        last_updated=datetime.now()
    )
    
    return stats