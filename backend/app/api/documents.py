from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from sqlalchemy.orm import Session
from typing import Optional, List
import os
import uuid

from app.db.database import get_db
from app.models.models import DocTemplate, GeneratedDoc, Project, User
from app.schemas.schemas import (
    DocTemplateCreate, DocTemplateResponse, APIResponse,
    GeneratedDocCreate, GeneratedDocResponse,
)
from app.deps.auth import get_current_user, get_current_manager_or_admin

router = APIRouter(prefix="/documents", tags=["Documents"])

# Simple file storage path (in production, use S3)
UPLOAD_DIR = "uploads/documents"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/templates", response_model=APIResponse)
def create_template(
    name: str = Query(...),
    category_filter: Optional[str] = Query(None),
    variables_schema: str = Query("[]"),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_manager_or_admin),
    db: Session = Depends(get_db)
):
    """Upload a document template."""
    import json
    
    # Save file
    file_extension = os.path.splitext(file.filename)[1] if file.filename else ".docx"
    file_id = str(uuid.uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{file_id}{file_extension}")
    
    with open(file_path, "wb") as buffer:
        buffer.write(file.file.read())
    
    # Parse category_filter
    cat_filter = None
    if category_filter:
        try:
            cat_filter = json.loads(category_filter)
        except json.JSONDecodeError:
            pass
    
    # Parse variables_schema
    try:
        var_schema = json.loads(variables_schema)
    except json.JSONDecodeError:
        var_schema = []
    
    db_template = DocTemplate(
        name=name,
        category_filter=cat_filter,
        file_path_s3=file_path,
        variables_schema=var_schema,
    )
    db.add(db_template)
    db.commit()
    db.refresh(db_template)
    
    return APIResponse(
        success=True,
        data=db_template,
        message="Document template created successfully"
    )


@router.get("/templates", response_model=APIResponse)
def list_templates(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all document templates."""
    templates = db.query(DocTemplate).filter(
        DocTemplate.is_active == True
    ).offset(skip).limit(limit).all()
    
    return APIResponse(
        success=True,
        data=templates,
        message="Document templates retrieved successfully"
    )


@router.get("/templates/{template_id}", response_model=APIResponse)
def get_template(
    template_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific document template."""
    template = db.query(DocTemplate).filter(
        DocTemplate.id == template_id,
        DocTemplate.is_active == True
    ).first()
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document template not found"
        )
    
    return APIResponse(
        success=True,
        data=template,
        message="Document template retrieved successfully"
    )


@router.delete("/templates/{template_id}", response_model=APIResponse)
def delete_template(
    template_id: int,
    current_user: User = Depends(get_current_manager_or_admin),
    db: Session = Depends(get_db)
):
    """Soft delete a document template."""
    template = db.query(DocTemplate).filter(DocTemplate.id == template_id).first()
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document template not found"
        )
    
    template.is_active = False
    db.commit()
    
    return APIResponse(
        success=True,
        message="Document template deleted successfully"
    )


@router.post("/generate", response_model=APIResponse)
def generate_document(
    project_id: int,
    template_id: int,
    variables: dict,
    current_user: User = Depends(get_current_manager_or_admin),
    db: Session = Depends(get_db)
):
    """
    Generate a document from a template.
    In production, this would use docxtpl or similar to fill the template.
    """
    # Get template
    template = db.query(DocTemplate).filter(
        DocTemplate.id == template_id,
        DocTemplate.is_active == True
    ).first()
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document template not found"
        )
    
    # Get project
    project = db.query(Project).filter(Project.id == project_id).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # In production: generate actual document using docxtpl
    # For now, create a placeholder
    file_id = str(uuid.uuid4())
    generated_file_path = os.path.join(UPLOAD_DIR, f"generated_{file_id}.pdf")
    
    # Create placeholder file
    with open(generated_file_path, "w") as f:
        f.write(f"Generated document for project {project_id}\n")
        f.write(f"Template: {template.name}\n")
        f.write(f"Variables: {variables}")
    
    db_doc = GeneratedDoc(
        project_id=project_id,
        template_id=template_id,
        file_path_s3=generated_file_path,
    )
    db.add(db_doc)
    db.commit()
    db.refresh(db_doc)
    
    return APIResponse(
        success=True,
        data=db_doc,
        message="Document generated successfully"
    )


@router.get("/projects/{project_id}", response_model=APIResponse)
def list_project_documents(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all generated documents for a project."""
    documents = db.query(GeneratedDoc).filter(
        GeneratedDoc.project_id == project_id
    ).all()
    
    return APIResponse(
        success=True,
        data=documents,
        message="Documents retrieved successfully"
    )


@router.post("/{doc_id}/send", response_model=APIResponse)
def send_document(
    doc_id: int,
    sent_via: str = Query(..., pattern="^(email|tg|vk)$"),
    current_user: User = Depends(get_current_manager_or_admin),
    db: Session = Depends(get_db)
):
    """Mark document as sent via specified channel."""
    from datetime import datetime
    
    doc = db.query(GeneratedDoc).filter(GeneratedDoc.id == doc_id).first()
    
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    doc.sent_via = sent_via
    doc.sent_at = datetime.utcnow()
    db.commit()
    db.refresh(doc)
    
    return APIResponse(
        success=True,
        data=doc,
        message=f"Document marked as sent via {sent_via}"
    )


@router.get("/{doc_id}/download", response_model=APIResponse)
def download_document(
    doc_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get document file path for download."""
    doc = db.query(GeneratedDoc).filter(GeneratedDoc.id == doc_id).first()
    
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    if not os.path.exists(doc.file_path_s3):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document file not found"
        )
    
    return APIResponse(
        success=True,
        data={"file_path": doc.file_path_s3},
        message="Document ready for download"
    )
