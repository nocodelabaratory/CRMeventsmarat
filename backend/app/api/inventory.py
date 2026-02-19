from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import Optional
from datetime import date

from app.db.database import get_db
from app.models.models import InventoryItem, InventoryBooking, InventoryType, Estimate, EstimateType, Project, User
from app.schemas.schemas import (
    InventoryItemCreate, InventoryItemUpdate, InventoryItemResponse, APIResponse,
    InventoryBookingCreate, InventoryBookingResponse,
    InventoryAvailabilityCheck, InventoryAvailabilityResponse,
    EstimateCreate, EstimateUpdate, EstimateResponse,
)
from app.deps.auth import get_current_user, get_current_manager_or_admin

router = APIRouter(prefix="/inventory", tags=["Inventory"])


@router.post("/items", response_model=APIResponse)
def create_item(
    item_data: InventoryItemCreate,
    current_user: User = Depends(get_current_manager_or_admin),
    db: Session = Depends(get_db)
):
    """Create a new inventory item."""
    db_item = InventoryItem(
        name=item_data.name,
        type=item_data.type,
        unit_price_rent=item_data.unit_price_rent,
        unit_price_buy=item_data.unit_price_buy,
        quantity_total=item_data.quantity_total,
        image_url=item_data.image_url,
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return APIResponse(
        success=True,
        data=db_item,
        message="Inventory item created successfully"
    )


@router.get("/items", response_model=APIResponse)
def list_items(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    item_type: Optional[InventoryType] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all inventory items."""
    query = db.query(InventoryItem).filter(InventoryItem.is_active == True)
    
    if item_type:
        query = query.filter(InventoryItem.type == item_type)
    
    if search:
        query = query.filter(InventoryItem.name.ilike(f"%{search}%"))
    
    items = query.offset(skip).limit(limit).all()
    
    return APIResponse(
        success=True,
        data=items,
        message="Inventory items retrieved successfully"
    )


@router.get("/items/{item_id}", response_model=APIResponse)
def get_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific inventory item."""
    item = db.query(InventoryItem).filter(
        InventoryItem.id == item_id,
        InventoryItem.is_active == True
    ).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inventory item not found"
        )
    
    return APIResponse(
        success=True,
        data=item,
        message="Inventory item retrieved successfully"
    )


@router.put("/items/{item_id}", response_model=APIResponse)
def update_item(
    item_id: int,
    item_data: InventoryItemUpdate,
    current_user: User = Depends(get_current_manager_or_admin),
    db: Session = Depends(get_db)
):
    """Update an inventory item."""
    item = db.query(InventoryItem).filter(InventoryItem.id == item_id).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inventory item not found"
        )
    
    update_data = item_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(item, field, value)
    
    db.commit()
    db.refresh(item)
    
    return APIResponse(
        success=True,
        data=item,
        message="Inventory item updated successfully"
    )


@router.delete("/items/{item_id}", response_model=APIResponse)
def delete_item(
    item_id: int,
    current_user: User = Depends(get_current_manager_or_admin),
    db: Session = Depends(get_db)
):
    """Soft delete an inventory item."""
    item = db.query(InventoryItem).filter(InventoryItem.id == item_id).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inventory item not found"
        )
    
    item.is_active = False
    db.commit()
    
    return APIResponse(
        success=True,
        message="Inventory item deleted successfully"
    )


# === Inventory Availability Check ===
# Critical algorithm: check date overlap for reusable items

@router.post("/check-availability", response_model=APIResponse)
def check_availability(
    availability_data: InventoryAvailabilityCheck,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Check if an item is available for the given date range.
    Uses SQL date overlap detection: (start_a <= end_b) AND (end_a >= start_b)
    """
    item = db.query(InventoryItem).filter(InventoryItem.id == availability_data.item_id).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inventory item not found"
        )
    
    # Find overlapping bookings
    overlapping_bookings = db.query(InventoryBooking).filter(
        InventoryBooking.item_id == availability_data.item_id,
        and_(
            InventoryBooking.date_start <= availability_data.date_end,
            InventoryBooking.date_end >= availability_data.date_start,
        )
    ).all()
    
    # Calculate total booked quantity
    booked_quantity = sum(b.quantity for b in overlapping_bookings)
    available_quantity = item.quantity_total - booked_quantity
    
    return APIResponse(
        success=True,
        data=InventoryAvailabilityResponse(
            available=available_quantity >= availability_data.quantity,
            available_quantity=available_quantity,
            booked_quantity=booked_quantity,
        ),
        message="Availability checked successfully"
    )


# === Inventory Bookings ===

@router.post("/bookings", response_model=APIResponse)
def create_booking(
    booking_data: InventoryBookingCreate,
    current_user: User = Depends(get_current_manager_or_admin),
    db: Session = Depends(get_db)
):
    """Create an inventory booking."""
    # Check availability first
    overlapping_bookings = db.query(InventoryBooking).filter(
        InventoryBooking.item_id == booking_data.item_id,
        InventoryBooking.project_id != booking_data.project_id,
        and_(
            InventoryBooking.date_start <= booking_data.date_end,
            InventoryBooking.date_end >= booking_data.date_start,
        )
    ).all()
    
    item = db.query(InventoryItem).filter(InventoryItem.id == booking_data.item_id).first()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inventory item not found"
        )
    
    booked_quantity = sum(b.quantity for b in overlapping_bookings)
    if item.quantity_total - booked_quantity < booking_data.quantity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Not enough items available for the selected dates"
        )
    
    db_booking = InventoryBooking(
        item_id=booking_data.item_id,
        project_id=booking_data.project_id,
        date_start=booking_data.date_start,
        date_end=booking_data.date_end,
        quantity=booking_data.quantity,
    )
    db.add(db_booking)
    db.commit()
    db.refresh(db_booking)
    
    return APIResponse(
        success=True,
        data=db_booking,
        message="Booking created successfully"
    )


@router.get("/projects/{project_id}/bookings", response_model=APIResponse)
def list_project_bookings(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all bookings for a project."""
    bookings = db.query(InventoryBooking).filter(
        InventoryBooking.project_id == project_id
    ).all()
    
    return APIResponse(
        success=True,
        data=bookings,
        message="Bookings retrieved successfully"
    )


# === Estimates ===

@router.post("/estimates", response_model=APIResponse)
def create_estimate(
    estimate_data: EstimateCreate,
    current_user: User = Depends(get_current_manager_or_admin),
    db: Session = Depends(get_db)
):
    """Create an estimate item for a project."""
    # Get item price if item_id provided
    price_per_unit = estimate_data.price_per_unit
    if estimate_data.item_id:
        item = db.query(InventoryItem).filter(InventoryItem.id == estimate_data.item_id).first()
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Inventory item not found"
            )
        if estimate_data.type == EstimateType.rent:
            price_per_unit = price_per_unit or item.unit_price_rent
        else:
            price_per_unit = price_per_unit or item.unit_price_buy
    
    total_price = price_per_unit * estimate_data.quantity
    
    db_estimate = Estimate(
        project_id=estimate_data.project_id,
        item_id=estimate_data.item_id,
        custom_name=estimate_data.custom_name,
        type=estimate_data.type,
        quantity=estimate_data.quantity,
        price_per_unit=price_per_unit,
        total_price=total_price,
    )
    db.add(db_estimate)
    db.commit()
    db.refresh(db_estimate)
    
    return APIResponse(
        success=True,
        data=db_estimate,
        message="Estimate item created successfully"
    )


@router.get("/projects/{project_id}/estimates", response_model=APIResponse)
def list_estimates(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all estimates for a project."""
    estimates = db.query(Estimate).filter(
        Estimate.project_id == project_id
    ).all()
    
    # Calculate total
    total = sum(e.total_price for e in estimates)
    
    return APIResponse(
        success=True,
        data={
            "items": estimates,
            "total": total,
        },
        message="Estimates retrieved successfully"
    )


@router.put("/estimates/{estimate_id}", response_model=APIResponse)
def update_estimate(
    estimate_id: int,
    estimate_data: EstimateUpdate,
    current_user: User = Depends(get_current_manager_or_admin),
    db: Session = Depends(get_db)
):
    """Update an estimate item."""
    estimate = db.query(Estimate).filter(Estimate.id == estimate_id).first()
    
    if not estimate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Estimate item not found"
        )
    
    update_data = estimate_data.model_dump(exclude_unset=True)
    
    # Recalculate total if quantity or price changed
    if "quantity" in update_data or "price_per_unit" in update_data:
        quantity = update_data.get("quantity", estimate.quantity)
        price = update_data.get("price_per_unit", estimate.price_per_unit)
        update_data["total_price"] = quantity * price
    
    for field, value in update_data.items():
        setattr(estimate, field, value)
    
    db.commit()
    db.refresh(estimate)
    
    return APIResponse(
        success=True,
        data=estimate,
        message="Estimate item updated successfully"
    )


@router.delete("/estimates/{estimate_id}", response_model=APIResponse)
def delete_estimate(
    estimate_id: int,
    current_user: User = Depends(get_current_manager_or_admin),
    db: Session = Depends(get_db)
):
    """Delete an estimate item."""
    estimate = db.query(Estimate).filter(Estimate.id == estimate_id).first()
    
    if not estimate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Estimate item not found"
        )
    
    db.delete(estimate)
    db.commit()
    
    return APIResponse(
        success=True,
        message="Estimate item deleted successfully"
    )
