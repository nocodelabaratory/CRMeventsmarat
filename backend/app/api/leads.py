from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.db.database import get_db
from app.models.models import Lead, LeadStatus, User
from app.schemas.schemas import (
    LeadCreate, LeadUpdate, LeadResponse, APIResponse,
    LeadMessageCreate, LeadMessageResponse,
)
from app.deps.auth import get_current_manager_or_admin, get_current_user

router = APIRouter(prefix="/leads", tags=["Leads"])


@router.post("", response_model=APIResponse)
def create_lead(
    lead_data: LeadCreate,
    current_user: User = Depends(get_current_manager_or_admin),
    db: Session = Depends(get_db)
):
    """Create a new lead."""
    db_lead = Lead(
        client_name=lead_data.client_name,
        contact_info=lead_data.contact_info,
        source=lead_data.source,
        assigned_manager_id=lead_data.assigned_manager_id or current_user.id,
    )
    db.add(db_lead)
    db.commit()
    db.refresh(db_lead)
    
    return APIResponse(
        success=True,
        data={"id": db_lead.id, **lead_data.model_dump()},
        message="Lead created successfully"
    )


@router.get("", response_model=APIResponse)
def list_leads(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    status_filter: Optional[LeadStatus] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all leads with optional filtering."""
    query = db.query(Lead)
    
    if status_filter:
        query = query.filter(Lead.status == status_filter)
    
    # Managers see only their leads, admins see all
    if current_user.role.value == "manager":
        query = query.filter(Lead.assigned_manager_id == current_user.id)
    
    leads = query.offset(skip).limit(limit).all()
    
    return APIResponse(
        success=True,
        data=leads,
        message="Leads retrieved successfully"
    )


@router.get("/{lead_id}", response_model=APIResponse)
def get_lead(
    lead_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific lead."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    # Check permissions
    if current_user.role.value == "manager" and lead.assigned_manager_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    return APIResponse(
        success=True,
        data=lead,
        message="Lead retrieved successfully"
    )


@router.put("/{lead_id}", response_model=APIResponse)
def update_lead(
    lead_id: int,
    lead_data: LeadUpdate,
    current_user: User = Depends(get_current_manager_or_admin),
    db: Session = Depends(get_db)
):
    """Update a lead."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    # Check permissions
    if current_user.role.value == "manager" and lead.assigned_manager_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    update_data = lead_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(lead, field, value)
    
    db.commit()
    db.refresh(lead)
    
    return APIResponse(
        success=True,
        data=lead,
        message="Lead updated successfully"
    )


@router.delete("/{lead_id}", response_model=APIResponse)
def delete_lead(
    lead_id: int,
    current_user: User = Depends(get_current_manager_or_admin),
    db: Session = Depends(get_db)
):
    """Delete a lead."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    # Check permissions
    if current_user.role.value == "manager" and lead.assigned_manager_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    db.delete(lead)
    db.commit()
    
    return APIResponse(
        success=True,
        message="Lead deleted successfully"
    )


# === Lead Messages ===

@router.post("/{lead_id}/messages", response_model=APIResponse)
def create_message(
    lead_id: int,
    message_data: LeadMessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add a message to a lead."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    db_message = LeadMessage(
        lead_id=lead_id,
        direction=message_data.direction,
        content=message_data.content,
        platform_message_id=message_data.platform_message_id,
    )
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    
    return APIResponse(
        success=True,
        data=db_message,
        message="Message added successfully"
    )


@router.get("/{lead_id}/messages", response_model=APIResponse)
def list_messages(
    lead_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get messages for a lead."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    messages = db.query(LeadMessage).filter(
        LeadMessage.lead_id == lead_id
    ).order_by(LeadMessage.timestamp).offset(skip).limit(limit).all()
    
    return APIResponse(
        success=True,
        data=messages,
        message="Messages retrieved successfully"
    )
