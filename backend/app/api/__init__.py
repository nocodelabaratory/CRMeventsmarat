from app.api.auth import router as auth_router
from app.api.leads import router as leads_router
from app.api.projects import router as projects_router
from app.api.inventory import router as inventory_router
from app.api.documents import router as documents_router
from app.api.dashboard import router as dashboard_router

__all__ = [
    "auth_router",
    "leads_router",
    "projects_router",
    "inventory_router",
    "documents_router",
    "dashboard_router",
]
