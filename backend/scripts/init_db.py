"""
Script to initialize database with sample data.
Run: python scripts/init_db.py
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.database import SessionLocal, Base, engine
from app.models.models import User, UserRole, Lead, LeadStatus, Project, ProjectStatus, Task, TaskStatus
from app.models.models import ProjectTemplate, TaskTemplate, InventoryItem, InventoryType
from app.core.security import get_password_hash
from datetime import datetime, timedelta

def init_db():
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Create admin user
        admin = User(
            name="Admin User",
            email="admin@eventdecor.ru",
            password_hash=get_password_hash("admin123"),
            role=UserRole.admin,
        )
        db.add(admin)
        
        # Create manager user
        manager = User(
            name="Ivan Manager",
            email="manager@eventdecor.ru",
            password_hash=get_password_hash("manager123"),
            role=UserRole.manager,
        )
        db.add(manager)
        
        # Create executor user
        executor = User(
            name="Petr Decorator",
            email="executor@eventdecor.ru",
            password_hash=get_password_hash("executor123"),
            role=UserRole.executor,
        )
        db.add(executor)
        
        # Create project templates
        wedding_template = ProjectTemplate(
            category_key="wedding",
            name="Свадьба",
            default_duration_days=30,
        )
        db.add(wedding_template)
        
        # Task templates for wedding
        wedding_tasks = [
            TaskTemplate(title="Согласовать концепцию", description="Обсудить с клиентом стиль и цвета", days_before_event=25, required_report=False),
            TaskTemplate(title="Подобрать декор", description="Составить смету", days_before_event=20, required_report=False),
            TaskTemplate(title="Закупить материалы", description="Цветы, шары, расходники", days_before_event=7, required_report=True),
            TaskTemplate(title="Смонтировать декор", description="Установка на площадке", days_before_event=1, required_report=True),
            TaskTemplate(title="Демонтаж", description="Снять декор после мероприятия", days_before_event=0, required_report=True),
        ]
        for task in wedding_tasks:
            task.project_template = wedding_template
            db.add(task)
        
        # Create sample inventory items
        items = [
            InventoryItem(name="Арочная конструкция 'Классика'", type=InventoryType.reusable, unit_price_rent=5000, unit_price_buy=50000, quantity_total=10),
            InventoryItem(name="Флористическая стойка", type=InventoryType.reusable, unit_price_rent=1500, unit_price_buy=15000, quantity_total=20),
            InventoryItem(name="Букет невесты (пионы)", type=InventoryType.consumable, unit_price_rent=0, unit_price_buy=7000, quantity_total=50),
            InventoryItem(name="Воздушные шары (набор)", type=InventoryType.consumable, unit_price_rent=0, unit_price_buy=500, quantity_total=200),
            InventoryItem(name="Скатерть белая 3м", type=InventoryType.reusable, unit_price_rent=300, unit_price_buy=3000, quantity_total=100),
            InventoryItem(name="Подсвечник стеклянный", type=InventoryType.reusable, unit_price_rent=200, unit_price_buy=2000, quantity_total=80),
        ]
        for item in items:
            db.add(item)
        
        # Create sample leads
        leads = [
            Lead(client_name="Александр и Мария", contact_info={"phone": "+7-900-123-45-67", "email": "am@example.com"}, source="vk", status=LeadStatus.new, assigned_manager_id=2),
            Lead(client_name="ООО 'Корпорация'", contact_info={"phone": "+7-900-987-65-43", "email": "corp@example.com"}, source="manual", status=LeadStatus.contact, assigned_manager_id=2),
            Lead(client_name="Елена (Новый год)", contact_info={"phone": "+7-900-555-35-35"}, source="tg", status=LeadStatus.call, assigned_manager_id=2),
        ]
        for lead in leads:
            db.add(lead)
        
        # Create sample project
        project = Project(
            title="Свадьба Александр & Мария",
            client_type="individual",
            event_type="wedding",
            location_address="ул. Праздничная, д. 1, ресторан 'Grand'",
            location_coords={"lat": 55.7558, "lng": 37.6173},
            start_date=datetime.now() + timedelta(days=30),
            end_date=datetime.now() + timedelta(days=30, hours=12),
            status=ProjectStatus.planning,
            responsible_user_id=2,
            lead_id=1,
        )
        db.add(project)
        
        db.commit()
        
        print("✅ Database initialized successfully!")
        print("\n📋 Test users created:")
        print("  Admin:    admin@eventdecor.ru    / admin123")
        print("  Manager:  manager@eventdecor.ru  / manager123")
        print("  Executor: executor@eventdecor.ru / executor123")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
