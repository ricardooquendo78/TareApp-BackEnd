from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from database.database import get_session
from models.auth_models import User
from models.task_model import Task, TaskStatus
from schemas.task_schema import TaskCreate, TaskResponse, TaskUpdate
from utils.auth_utils import get_current_user
from datetime import datetime

router = APIRouter()

@router.post("/", response_model=TaskResponse)
def create_task(
    task: TaskCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    # Verificar que el usuario pertenece al hogar
    if current_user.household_id != task.household_id:
        raise HTTPException(status_code=403, detail="No perteneces a este hogar")
    
    # 🔥 DETERMINAR STATUS AUTOMÁTICAMENTE
    status = TaskStatus.PENDING
    if task.due_date and task.due_date < datetime.now():
        status = TaskStatus.OVERDUE  # Si la fecha ya pasó, marcar como vencida
        print(f"⚠️ Tarea creada como VENCIDA - due_date: {task.due_date}")
    
    db_task = Task(
        **task.dict(),
        created_by=current_user.id,
        status=status  # Usar el status determinado
    )
    
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    
    print(f"✅ Tarea creada: {db_task.title} - Status: {db_task.status}")
    return db_task

@router.get("/household/{household_id}", response_model=list[TaskResponse])
def get_household_tasks(
    household_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    # Verificar que el usuario pertenece al hogar
    if current_user.household_id != household_id and not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="No tienes acceso a estas tareas")
    
    tasks = session.exec(select(Task).where(Task.household_id == household_id)).all()
    
    # 🔥 ACTUALIZAR STATUS DE TAREAS VENCIDAS
    for task in tasks:
        if (task.due_date and 
            task.due_date < datetime.now() and 
            task.status not in [TaskStatus.COMPLETED, TaskStatus.OVERDUE]):
            task.status = TaskStatus.OVERDUE
            session.add(task)
            print(f"🔄 Tarea actualizada a VENCIDA: {task.title}")
    
    session.commit()
    
    return tasks

@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    
    # Verificar que el usuario pertenece al hogar de la tarea
    if current_user.household_id != task.household_id and not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="No tienes acceso a esta tarea")
    
    # 🔥 VERIFICAR SI LA TAREA ESTÁ VENCIDA
    if (task.due_date and 
        task.due_date < datetime.now() and 
        task.status not in [TaskStatus.COMPLETED, TaskStatus.OVERDUE]):
        task.status = TaskStatus.OVERDUE
        session.add(task)
        session.commit()
        print(f"🔄 Tarea actualizada a VENCIDA al consultar: {task.title}")
    
    return task

@router.put("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    task_update: TaskUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    
    # Verificar permisos
    if current_user.household_id != task.household_id:
        raise HTTPException(status_code=403, detail="No tienes acceso a esta tarea")
    
    # Actualizar campos
    for field, value in task_update.dict(exclude_unset=True).items():
        setattr(task, field, value)
    
    task.updated_at = datetime.now()
    session.add(task)
    session.commit()
    session.refresh(task)
    
    return task

@router.delete("/{task_id}")
def delete_task(
    task_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    
    # Solo el creador o superusuario puede eliminar
    if task.created_by != current_user.id and not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="No tienes permisos para eliminar esta tarea")
    
    session.delete(task)
    session.commit()
    
    return {"message": "Tarea eliminada correctamente"}