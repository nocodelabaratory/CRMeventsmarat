from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, extract, case
from datetime import datetime, date
from typing import Optional

from app.db.database import get_db
from app.models.models import (
    User, Lead, LeadStatus, Project, ProjectStatus, Task, TaskStatus,
    Estimate, EstimateType, InventoryItem,
)
from app.schemas.schemas import APIResponse
from app.deps.auth import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/overview", response_model=APIResponse)
def get_dashboard_overview(
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get dashboard overview with key metrics."""
    
    # Default to last 30 days if no dates provided
    if not start_date:
        from datetime import timedelta
        start_date = date.today() - timedelta(days=30)
    if not end_date:
        end_date = date.today()
    
    # Build base query filters
    project_filter = [
        Project.start_date >= start_date,
        Project.start_date <= end_date,
    ]
    
    lead_filter = [
        Lead.created_at >= datetime.combine(start_date, datetime.min.time()),
        Lead.created_at <= datetime.combine(end_date, datetime.max.time()),
    ]
    
    # Total revenue (sum of all estimates)
    total_revenue = db.query(func.sum(Estimate.total_price)).filter(
        Estimate.project_id.in_(
            db.query(Project.id).filter(*project_filter)
        )
    ).scalar() or 0
    
    # Count projects by status
    projects_by_status = db.query(
        Project.status, func.count(Project.id)
    ).filter(*project_filter).group_by(Project.status).all()
    
    # Count leads by status
    leads_by_status = db.query(
        Lead.status, func.count(Lead.id)
    ).filter(*lead_filter).group_by(Lead.status).all()
    
    # Total leads
    total_leads = sum(count for _, count in leads_by_status)
    
    # Won deals
    won_deals = db.query(func.count(Lead.id)).filter(
        Lead.status == LeadStatus.deal_won,
        *lead_filter
    ).scalar() or 0
    
    # Lost deals
    lost_deals = db.query(func.count(Lead.id)).filter(
        Lead.status == LeadStatus.deal_lost,
        *lead_filter
    ).scalar() or 0
    
    # Conversion rate
    conversion_rate = (won_deals / total_leads * 100) if total_leads > 0 else 0
    
    # Tasks overdue
    overdue_tasks = db.query(func.count(Task.id)).filter(
        Task.status.not_in([TaskStatus.done, TaskStatus.report_submitted]),
        Task.deadline < datetime.utcnow()
    ).scalar() or 0
    
    return APIResponse(
        success=True,
        data={
            "total_revenue": total_revenue,
            "total_leads": total_leads,
            "won_deals": won_deals,
            "lost_deals": lost_deals,
            "conversion_rate": round(conversion_rate, 2),
            "projects_by_status": {status.value: count for status, count in projects_by_status},
            "leads_by_status": {status.value: count for status, count in leads_by_status},
            "overdue_tasks": overdue_tasks,
            "period": {"start": start_date, "end": end_date},
        },
        message="Dashboard overview retrieved successfully"
    )


@router.get("/managers", response_model=APIResponse)
def get_managers_performance(
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get managers performance metrics."""
    from datetime import timedelta
    
    if not start_date:
        start_date = date.today() - timedelta(days=30)
    if not end_date:
        end_date = date.today()
    
    managers = db.query(User).filter(User.role == "manager").all()
    
    results = []
    for manager in managers:
        # Total leads assigned
        total_leads = db.query(func.count(Lead.id)).filter(
            Lead.assigned_manager_id == manager.id,
            Lead.created_at >= datetime.combine(start_date, datetime.min.time()),
            Lead.created_at <= datetime.combine(end_date, datetime.max.time()),
        ).scalar() or 0
        
        # Won deals
        won_deals = db.query(func.count(Lead.id)).filter(
            Lead.assigned_manager_id == manager.id,
            Lead.status == LeadStatus.deal_won,
            Lead.created_at >= datetime.combine(start_date, datetime.min.time()),
            Lead.created_at <= datetime.combine(end_date, datetime.max.time()),
        ).scalar() or 0
        
        # Conversion rate
        conversion_rate = (won_deals / total_leads * 100) if total_leads > 0 else 0
        
        # Revenue from won deals
        revenue = db.query(func.sum(Estimate.total_price)).filter(
            Estimate.project_id.in_(
                db.query(Project.id).filter(
                    Project.lead_id.in_(
                        db.query(Lead.id).filter(
                            Lead.assigned_manager_id == manager.id,
                            Lead.status == LeadStatus.deal_won,
                        )
                    )
                )
            )
        ).scalar() or 0
        
        results.append({
            "manager_id": manager.id,
            "manager_name": manager.name,
            "total_leads": total_leads,
            "won_deals": won_deals,
            "lost_deals": total_leads - won_deals,
            "conversion_rate": round(conversion_rate, 2),
            "revenue": revenue,
        })
    
    return APIResponse(
        success=True,
        data=results,
        message="Managers performance retrieved successfully"
    )


@router.get("/profitability", response_model=APIResponse)
def get_profitability_by_category(
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get profitability by client type and event type."""
    from datetime import timedelta
    
    if not start_date:
        start_date = date.today() - timedelta(days=30)
    if not end_date:
        end_date = date.today()
    
    # By client type
    by_client_type = db.query(
        Project.client_type,
        func.sum(Estimate.total_price).label("revenue")
    ).join(
        Estimate, Estimate.project_id == Project.id
    ).filter(
        Project.start_date >= start_date,
        Project.start_date <= end_date,
    ).group_by(Project.client_type).all()
    
    # By event type
    by_event_type = db.query(
        Project.event_type,
        func.sum(Estimate.total_price).label("revenue")
    ).join(
        Estimate, Estimate.project_id == Project.id
    ).filter(
        Project.start_date >= start_date,
        Project.start_date <= end_date,
    ).group_by(Project.event_type).all()
    
    return APIResponse(
        success=True,
        data={
            "by_client_type": {ct.value: rev for ct, rev in by_client_type},
            "by_event_type": {et.value: rev for et, rev in by_event_type},
        },
        message="Profitability data retrieved successfully"
    )


@router.get("/tasks-overdue", response_model=APIResponse)
def get_overdue_tasks(
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get list of overdue tasks with color coding info."""
    tasks = db.query(Task, Project.title.label("project_title")).join(
        Project, Task.project_id == Project.id
    ).filter(
        Task.status.not_in([TaskStatus.done, TaskStatus.report_submitted]),
        Task.deadline < datetime.utcnow()
    ).order_by(Task.deadline).limit(limit).all()
    
    result = []
    for task, project_title in tasks:
        # Calculate urgency
        time_diff = datetime.utcnow() - task.deadline
        days_overdue = time_diff.days
        
        # Color coding
        if days_overdue > 7:
            color = "red"  # Critical
        elif days_overdue > 1:
            color = "orange"  # Warning
        else:
            color = "yellow"  # Slightly overdue
        
        result.append({
            "task_id": task.id,
            "task_title": task.title,
            "project_title": project_title,
            "deadline": task.deadline,
            "days_overdue": days_overdue,
            "color": color,
            "executor_id": task.executor_id,
            "status": task.status.value,
        })
    
    return APIResponse(
        success=True,
        data=result,
        message="Overdue tasks retrieved successfully"
    )


@router.get("/tasks-upcoming", response_model=APIResponse)
def get_upcoming_tasks(
    days: int = Query(7, ge=1, le=30),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get tasks with upcoming deadlines (within N days)."""
    from datetime import timedelta
    
    now = datetime.utcnow()
    future = now + timedelta(days=days)
    
    tasks = db.query(Task, Project.title.label("project_title")).join(
        Project, Task.project_id == Project.id
    ).filter(
        Task.status.not_in([TaskStatus.done, TaskStatus.report_submitted]),
        Task.deadline >= now,
        Task.deadline <= future
    ).order_by(Task.deadline).all()
    
    result = []
    for task, project_title in tasks:
        # Color coding based on urgency
        time_diff = task.deadline - now
        hours_left = time_diff.total_seconds() / 3600
        
        if hours_left < 24:
            color = "yellow"  # Due within 24 hours
        else:
            color = "green"  # On track
        
        result.append({
            "task_id": task.id,
            "task_title": task.title,
            "project_title": project_title,
            "deadline": task.deadline,
            "hours_left": round(hours_left, 1),
            "color": color,
            "executor_id": task.executor_id,
            "status": task.status.value,
        })
    
    return APIResponse(
        success=True,
        data=result,
        message="Upcoming tasks retrieved successfully"
    )
