"""Settings API router — product profile CRUD."""

import logging

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.product_profile import ProductProfile
from app.schemas.product_profile import (
    ProductProfileCreate,
    ProductProfileResponse,
    ProductProfileUpdate,
)

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/settings/product-profile", response_model=dict)
def list_product_profiles(db: Session = Depends(get_db)):
    """Get all product profiles."""
    profiles = db.query(ProductProfile).order_by(ProductProfile.created_at.desc()).all()
    return {
        "code": 0,
        "data": [ProductProfileResponse.model_validate(p).model_dump() for p in profiles],
        "message": "success",
    }


@router.post("/settings/product-profile", response_model=dict)
def create_product_profile(
    data: ProductProfileCreate,
    db: Session = Depends(get_db),
):
    """Create a new product profile."""
    profile = ProductProfile(
        company_name=data.company_name,
        description=data.description,
        main_products=data.main_products,
        advantages=data.advantages,
        target_markets=data.target_markets,
        is_default=data.is_default,
    )

    # If setting as default, unset other defaults
    if profile.is_default:
        db.query(ProductProfile).filter(ProductProfile.is_default == True).update(
            {"is_default": False}
        )

    db.add(profile)
    db.commit()
    db.refresh(profile)
    return {
        "code": 0,
        "data": ProductProfileResponse.model_validate(profile).model_dump(),
        "message": "success",
    }


@router.put("/settings/product-profile/{profile_id}", response_model=dict)
def update_product_profile(
    profile_id: int,
    data: ProductProfileUpdate,
    db: Session = Depends(get_db),
):
    """Update a product profile."""
    profile = db.query(ProductProfile).filter(ProductProfile.id == profile_id).first()
    if not profile:
        return {
            "code": 1002,
            "data": None,
            "message": f"Product profile with id {profile_id} not found",
        }

    update_dict = data.model_dump(exclude_unset=True)

    # If setting as default, unset other defaults
    if update_dict.get("is_default") is True:
        db.query(ProductProfile).filter(
            ProductProfile.is_default == True,
            ProductProfile.id != profile_id,
        ).update({"is_default": False})

    for key, value in update_dict.items():
        setattr(profile, key, value)

    db.commit()
    db.refresh(profile)
    return {
        "code": 0,
        "data": ProductProfileResponse.model_validate(profile).model_dump(),
        "message": "success",
    }


@router.delete("/settings/product-profile/{profile_id}", response_model=dict)
def delete_product_profile(profile_id: int, db: Session = Depends(get_db)):
    """Delete a product profile."""
    profile = db.query(ProductProfile).filter(ProductProfile.id == profile_id).first()
    if not profile:
        return {
            "code": 1002,
            "data": None,
            "message": f"Product profile with id {profile_id} not found",
        }

    db.delete(profile)
    db.commit()
    return {"code": 0, "data": None, "message": "Product profile deleted successfully"}
