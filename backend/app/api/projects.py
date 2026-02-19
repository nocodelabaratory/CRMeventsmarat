from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.db.database import get_db
from app.models.models import Project, ProjectStatus, Task, TaskStatus, User, Lead
from app.schemas.schemas import (
    ProjectCreate, ProjectUpdate, ProjectResponse, APIResponse,
    TaskCreate, TaskUpdate, TaskResponse,
)
from app.deps.auth import get_current_user, get_current_manager_or_admin

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.post("", response_model=APIResponse)
def create_project(
    project_data: ProjectCreate,
    current_user: User = Depends(get_current_manager_or_admin),
    db: Session = Depends(get_db)
):
    """Create a new project."""
    # If lead_id provided, update lead status
    if project_data.lead_id:
        lead = db.query(Lead).filter(Lead.id == project_data.lead_id).first()
        if lead:
            lead.status = "deal_won"
    
    db_project = Project(
        title=project_data.title,
        client_type=project_data.client_type,
        event_type=project_data.event_type,
        location_address=project_data.location_address,
        location_coords=project_data.location_coords,
        start_date=project_data.start_date,
        end_date=project_data.end_date,
        lead_id=project_data.lead_id,
        responsible_user_id=project_data.responsible_user_id or current_user.id,
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    
    return APIResponse(
        success=True,
        data=db_project,
        message="Project created successfully"
    )


@router.get("", response_model=APIResponse)
def list_projects(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    status_filter: Optional[ProjectStatus] = None,
    event_type: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all projects with optional filtering."""
    query = db.query(Project)
    
    if status_filter:
        query = query.filter(Project.status == status_filter)
    
    if event_type:
        query = query.filter(Project.event_type == event_type)
    
    # Managers see only their projects, admins see all
    if current_user.role.value == "manager":
        query = query.filter(Project.responsible_user_id == current_user.id)
    
    projects = query.offset(skip).limit(limit).all()
    
    return APIResponse(
        success=True,
        data=projects,
        message="Projects retrieved successfully"
    )


@router.get("/{project_id}", response_model=APIResponse)
def get_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    return APIResponse(
        success=True,
        data=project,
        message="Project retrieved successfully"
    )


@router.put("/{project_id}", response_model=APIResponse)
def update_project(
    project_id: int,
    project_data: ProjectUpdate,
    current_user: User = Depends(get_current_manager_or_admin),
    db: Session = Depends(get_db)
):
    """Update a project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    update_data = project_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(project, field, value)
    
    db.commit()
    db.refresh(project)
    
    return APIResponse(
        success=True,
        data=project,
        message="Project updated successfully"
    )


@router.delete("/{project_id}", response_model=APIResponse)
def delete_project(
    project_id: int,
    current_user: User = Depends(get_current_manager_or_admin),
    db: Session = Depends(get_db)
):
    """Delete a project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    db.delete(project)
    db.commit()
    
    return APIResponse(
        success=True,
        message="Project deleted successfully"
    )


# === Tasks ===

@router.post("/{project_id}/tasks", response_model=APIResponse)
def create_task(
    project_id: int,
    task_data: TaskCreate,
    current_user: User = Depends(get_current_manager_or_admin),
    db: Session = Depends(get_db)
):
    """Create a new task in a project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    db_task = Task(
        project_id=project_id,
        title=task_data.title,
        description=task_data.description,
        deadline=task_data.deadline,
        executor_id=task_data.executor_id,
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    
    return APIResponse(
        success=True,
        data=db_task,
        message="Task created successfully"
    )


@router.get("/{project_id}/tasks", response_model=APIResponse)
def list_tasks(
    project_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    status_filter: Optional[TaskStatus] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List tasks for a project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    query = db.query(Task).filter(Task.project_id == project_id)
    
    if status_filter:
        query = query.filter(Task.status == status_filter)
    
    tasks = query.order_by(Task.deadline).offset(skip).limit(limit).all()
    
    return APIResponse(
        success=True,
        data=tasks,
        message="Tasks retrieved successfully"
    )


@router.put("/{project_id}/tasks/{task_id}", response_model=APIResponse)
def update_task(
    project_id: int,
    task_id: int,
    task_data: TaskUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a task."""
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.project_id == project_id
    ).first()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    update_data = task_data.model_dump(exclude_unset=True)
    
    # Auto-set completed_at when status changes to done
    if "status" in update_data and update_data["status"] == TaskStatus.done:
        update_data["completed_at"] = datetime.utcnow()
    
    for field, value in update_data.items():
        setattr(task, field, value)
    
    db.commit()
    db.refresh(task)
    
    return APIResponse(
        success=True,
        data=task,
        message="Task updated successfully"
    )


@router.delete("/{project_id}/tasks/{task_id}", response_model=APIResponse)
def delete_task(
    project_id: int,
    task_id: int,
    current_user: User = Depends(get_current_manager_or_admin),
    db: Session = Depends(get_db)
):
    """Delete a task."""
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.project_id == project_id
    ).first()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    db.delete(task)
    db.commit()
    
    return APIResponse(
        success=True,
        message="Task deleted successfully"
    )
