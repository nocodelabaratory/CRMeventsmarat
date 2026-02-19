from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from enum import Enum


# === Enums ===
class UserRole(str, Enum):
    admin = "admin"
    manager = "manager"
    executor = "executor"


class LeadStatus(str, Enum):
    new = "new"
    contact = "contact"
    call = "call"
    deal_won = "deal_won"
    deal_lost = "deal_lost"


class ProjectStatus(str, Enum):
    planning = "planning"
    active = "active"
    completed = "completed"
    archived = "archived"


class TaskStatus(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"
    report_submitted = "report_submitted"


class ClientType(str, Enum):
    individual = "individual"
    ip = "ip"
    legal = "legal"


class EventType(str, Enum):
    wedding = "wedding"
    corp = "corp"
    new_year = "new_year"
    other = "other"


class InventoryType(str, Enum):
    reusable = "reusable"
    consumable = "consumable"


class EstimateType(str, Enum):
    rent = "rent"
    buy = "buy"


# === Common Response Schema ===
class APIResponse(BaseModel):
    success: bool
    data: Optional[Any] = None
    message: Optional[str] = None


# === User Schemas ===
class UserBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    role: UserRole = UserRole.manager


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)


class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    role: Optional[UserRole] = None
    avatar: Optional[str] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    avatar: Optional[str] = None
    is_active: bool = True
    created_at: datetime


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# === Lead Schemas ===
class LeadBase(BaseModel):
    client_name: str = Field(..., min_length=1, max_length=200)
    contact_info: Dict[str, Any] = Field(default_factory=dict)
    source: str = "manual"


class LeadCreate(LeadBase):
    assigned_manager_id: Optional[int] = None


class LeadUpdate(BaseModel):
    client_name: Optional[str] = None
    contact_info: Optional[Dict[str, Any]] = None
    source: Optional[str] = None
    status: Optional[LeadStatus] = None
    assigned_manager_id: Optional[int] = None


class LeadResponse(LeadBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    status: LeadStatus
    assigned_manager_id: Optional[int] = None
    assigned_manager: Optional[UserResponse] = None
    created_at: datetime
    updated_at: Optional[datetime] = None


class LeadMessageBase(BaseModel):
    content: str = Field(..., min_length=1)


class LeadMessageCreate(LeadMessageBase):
    direction: str = "in"
    platform_message_id: Optional[str] = None


class LeadMessageResponse(LeadMessageBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    lead_id: int
    direction: str
    platform_message_id: Optional[str] = None
    timestamp: datetime


# === Project Schemas ===
class ProjectBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    client_type: ClientType = ClientType.individual
    event_type: EventType = EventType.other
    location_address: Optional[str] = None
    location_coords: Optional[Dict[str, float]] = None
    start_date: datetime
    end_date: datetime


class ProjectCreate(ProjectBase):
    lead_id: Optional[int] = None
    responsible_user_id: Optional[int] = None


class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    client_type: Optional[ClientType] = None
    event_type: Optional[EventType] = None
    location_address: Optional[str] = None
    location_coords: Optional[Dict[str, float]] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    status: Optional[ProjectStatus] = None
    responsible_user_id: Optional[int] = None
    budget: Optional[float] = None


class ProjectResponse(ProjectBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    lead_id: Optional[int] = None
    status: ProjectStatus
    responsible_user_id: Optional[int] = None
    responsible_user: Optional[UserResponse] = None
    lead: Optional[LeadResponse] = None
    budget: float = 0
    created_at: datetime
    updated_at: Optional[datetime] = None


# === Task Schemas ===
class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    deadline: datetime


class TaskCreate(TaskBase):
    project_id: int
    executor_id: Optional[int] = None


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    deadline: Optional[datetime] = None
    status: Optional[TaskStatus] = None
    executor_id: Optional[int] = None
    report_text: Optional[str] = None
    report_files: Optional[List[str]] = None


class TaskResponse(TaskBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    project_id: int
    status: TaskStatus
    executor_id: Optional[int] = None
    executor: Optional[UserResponse] = None
    report_text: Optional[str] = None
    report_files: List[str] = Field(default_factory=list)
    completed_at: Optional[datetime] = None
    created_at: datetime


# === Inventory Schemas ===
class InventoryItemBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    type: InventoryType
    unit_price_rent: float = 0
    unit_price_buy: float = 0
    quantity_total: int = 0
    image_url: Optional[str] = None


class InventoryItemCreate(InventoryItemBase):
    pass


class InventoryItemUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[InventoryType] = None
    unit_price_rent: Optional[float] = None
    unit_price_buy: Optional[float] = None
    quantity_total: Optional[int] = None
    image_url: Optional[str] = None
    is_active: Optional[bool] = None


class InventoryItemResponse(InventoryItemBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    is_active: bool = True
    created_at: datetime


class InventoryBookingBase(BaseModel):
    item_id: int
    date_start: date
    date_end: date
    quantity: int = 1


class InventoryBookingCreate(InventoryBookingBase):
    project_id: int


class InventoryBookingResponse(InventoryBookingBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    project_id: int
    created_at: datetime


class InventoryAvailabilityCheck(BaseModel):
    item_id: int
    date_start: date
    date_end: date
    quantity: int = 1


class InventoryAvailabilityResponse(BaseModel):
    available: bool
    available_quantity: int = 0
    booked_quantity: int = 0


# === Estimate Schemas ===
class EstimateBase(BaseModel):
    item_id: Optional[int] = None
    custom_name: Optional[str] = None
    type: EstimateType
    quantity: int = 1
    price_per_unit: float


class EstimateCreate(EstimateBase):
    project_id: int


class EstimateUpdate(BaseModel):
    item_id: Optional[int] = None
    custom_name: Optional[str] = None
    type: Optional[EstimateType] = None
    quantity: Optional[int] = None
    price_per_unit: Optional[float] = None


class EstimateResponse(EstimateBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    project_id: int
    total_price: float
    created_at: datetime
    item: Optional[InventoryItemResponse] = None


# === Document Schemas ===
class DocTemplateBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    category_filter: Optional[Dict[str, List[str]]] = None
    variables_schema: List[str] = Field(default_factory=list)


class DocTemplateCreate(DocTemplateBase):
    file_path_s3: str


class DocTemplateResponse(DocTemplateBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    file_path_s3: str
    is_active: bool = True
    created_at: datetime


class GeneratedDocBase(BaseModel):
    project_id: int
    template_id: int


class GeneratedDocCreate(GeneratedDocBase):
    file_path_s3: str


class GeneratedDocResponse(GeneratedDocBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    file_path_s3: str
    sent_via: Optional[str] = None
    sent_at: Optional[datetime] = None
    created_at: datetime
