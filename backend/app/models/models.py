import enum
from sqlalchemy import Column, Integer, String, Enum, DateTime, ForeignKey, Boolean, JSON, Float, Text, Date
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base


class UserRole(str, enum.Enum):
    """User roles."""
    admin = "admin"
    manager = "manager"
    executor = "executor"


class LeadStatus(str, enum.Enum):
    """Lead statuses."""
    new = "new"
    contact = "contact"
    call = "call"
    deal_won = "deal_won"
    deal_lost = "deal_lost"


class ProjectStatus(str, enum.Enum):
    """Project statuses."""
    planning = "planning"
    active = "active"
    completed = "completed"
    archived = "archived"


class TaskStatus(str, enum.Enum):
    """Task statuses."""
    todo = "todo"
    in_progress = "in_progress"
    done = "done"
    report_submitted = "report_submitted"


class ClientType(str, enum.Enum):
    """Client types."""
    individual = "individual"
    ip = "ip"
    legal = "legal"


class EventType(str, enum.Enum):
    """Event types."""
    wedding = "wedding"
    corp = "corp"
    new_year = "new_year"
    other = "other"


class InventoryType(str, enum.Enum):
    """Inventory item types."""
    reusable = "reusable"
    consumable = "consumable"


class EstimateType(str, enum.Enum):
    """Estimate item types."""
    rent = "rent"
    buy = "buy"


# === Users and Roles ===
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.manager)
    avatar = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    managed_leads = relationship("Lead", back_populates="assigned_manager", foreign_keys="Lead.assigned_manager_id")
    projects = relationship("Project", back_populates="responsible_user")
    tasks = relationship("Task", back_populates="executor")


# === CRM (Leads) ===
class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    client_name = Column(String(200), nullable=False)
    contact_info = Column(JSON, default=dict)  # {phone, email, social_id, etc.}
    source = Column(String(50), default="manual")  # vk, tg, insta, manual
    status = Column(Enum(LeadStatus), default=LeadStatus.new)
    assigned_manager_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    assigned_manager = relationship("User", back_populates="managed_leads", foreign_keys=[assigned_manager_id])
    messages = relationship("LeadMessage", back_populates="lead", cascade="all, delete-orphan")
    project = relationship("Project", back_populates="lead", uselist=False)


class LeadMessage(Base):
    __tablename__ = "lead_messages"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False)
    direction = Column(String(10), nullable=False)  # in/out
    content = Column(Text, nullable=False)
    platform_message_id = Column(String(255), nullable=True)  # Original message ID from platform
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    lead = relationship("Lead", back_populates="messages")


# === Projects (Task Tracker) ===
class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=True)
    title = Column(String(200), nullable=False)
    client_type = Column(Enum(ClientType), default=ClientType.individual)
    event_type = Column(Enum(EventType), default=EventType.other)
    location_address = Column(String(500), nullable=True)
    location_coords = Column(JSON, nullable=True)  # {lat, lng}
    start_date = Column(DateTime(timezone=True), nullable=False)
    end_date = Column(DateTime(timezone=True), nullable=False)
    status = Column(Enum(ProjectStatus), default=ProjectStatus.planning)
    responsible_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    budget = Column(Float, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    lead = relationship("Lead", back_populates="project")
    responsible_user = relationship("User", back_populates="projects")
    tasks = relationship("Task", back_populates="project", cascade="all, delete-orphan")
    estimates = relationship("Estimate", back_populates="project", cascade="all, delete-orphan")
    inventory_bookings = relationship("InventoryBooking", back_populates="project", cascade="all, delete-orphan")
    generated_docs = relationship("GeneratedDoc", back_populates="project", cascade="all, delete-orphan")


class ProjectTemplate(Base):
    __tablename__ = "project_templates"

    id = Column(Integer, primary_key=True, index=True)
    category_key = Column(String(50), nullable=False, unique=True)  # wedding/corp/new_year
    name = Column(String(100), nullable=False)
    default_duration_days = Column(Integer, default=30)
    task_templates = relationship("TaskTemplate", back_populates="project_template", cascade="all, delete-orphan")


class TaskTemplate(Base):
    __tablename__ = "task_templates"

    id = Column(Integer, primary_key=True, index=True)
    project_template_id = Column(Integer, ForeignKey("project_templates.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    days_before_event = Column(Integer, default=0)  # Deadline = event_date - N days
    required_report = Column(Boolean, default=False)

    # Relationships
    project_template = relationship("ProjectTemplate", back_populates="task_templates")


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    deadline = Column(DateTime(timezone=True), nullable=False)
    status = Column(Enum(TaskStatus), default=TaskStatus.todo)
    executor_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    report_text = Column(Text, nullable=True)
    report_files = Column(JSON, default=list)  # List of file URLs
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    project = relationship("Project", back_populates="tasks")
    executor = relationship("User", back_populates="tasks")


# === Inventory (Warehouse) ===
class InventoryItem(Base):
    __tablename__ = "inventory_items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    type = Column(Enum(InventoryType), nullable=False)
    unit_price_rent = Column(Float, default=0)
    unit_price_buy = Column(Float, default=0)
    quantity_total = Column(Integer, default=0)
    image_url = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    bookings = relationship("InventoryBooking", back_populates="item")
    estimates = relationship("Estimate", back_populates="item")


class InventoryBooking(Base):
    __tablename__ = "inventory_bookings"

    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("inventory_items.id"), nullable=False)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    date_start = Column(Date, nullable=False)
    date_end = Column(Date, nullable=False)
    quantity = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    item = relationship("InventoryItem", back_populates="bookings")
    project = relationship("Project", back_populates="inventory_bookings")


class Estimate(Base):
    __tablename__ = "estimates"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    item_id = Column(Integer, ForeignKey("inventory_items.id"), nullable=True)
    custom_name = Column(String(200), nullable=True)  # For custom items not in inventory
    type = Column(Enum(EstimateType), nullable=False)
    quantity = Column(Integer, default=1)
    price_per_unit = Column(Float, nullable=False)
    total_price = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    project = relationship("Project", back_populates="estimates")
    item = relationship("InventoryItem", back_populates="estimates")


# === Document Management ===
class DocTemplate(Base):
    __tablename__ = "doc_templates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    category_filter = Column(JSON, nullable=True)  # {client_types: [], event_types: []}
    file_path_s3 = Column(String(500), nullable=False)
    variables_schema = Column(JSON, default=list)  # ["fio", "passport", "service"]
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class GeneratedDoc(Base):
    __tablename__ = "generated_docs"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    template_id = Column(Integer, ForeignKey("doc_templates.id"), nullable=False)
    file_path_s3 = Column(String(500), nullable=False)
    sent_via = Column(String(50), nullable=True)  # email, tg, vk
    sent_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    project = relationship("Project", back_populates="generated_docs")
