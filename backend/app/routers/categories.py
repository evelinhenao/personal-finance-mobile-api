
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryResponse
from app.models.transaction import Transaction

router = APIRouter(
    prefix="/categories",
    tags=["Categories"]
)


# CREATE CATEGORY
@router.post("/", response_model=CategoryResponse)
def create_category(
    category: CategoryCreate,
    db: Session = Depends(get_db)
):
    existing_category = db.query(Category).filter(
        Category.name == category.name
    ).first()

    if existing_category:
        raise HTTPException(
            status_code=409,
            detail="Category already exists"
        )

    new_category = Category(
        name=category.name,
        description=category.description,
        is_default=False
    )

    db.add(new_category)
    db.commit()
    db.refresh(new_category)

    return new_category


# GET ALL CATEGORIES
@router.get("/", response_model=list[CategoryResponse])
def get_categories(
    db: Session = Depends(get_db)
):
    return db.query(Category).order_by(Category.name).all()


# GET CATEGORY BY ID
@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(
    category_id: int,
    db: Session = Depends(get_db)
):
    category = db.query(Category).filter(
        Category.id == category_id
    ).first()

    if category is None:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    return category


# UPDATE CATEGORY
@router.put("/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: int,
    category: CategoryCreate,
    db: Session = Depends(get_db)
):
    existing_category = db.query(Category).filter(
        Category.id == category_id
    ).first()

    if existing_category is None:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    duplicate_category = db.query(Category).filter(
        Category.name == category.name,
        Category.id != category_id
    ).first()

    if duplicate_category:
        raise HTTPException(
            status_code=409,
            detail="Category name already exists"
        )

    existing_category.name = category.name
    existing_category.description = category.description

    db.commit()
    db.refresh(existing_category)

    return existing_category


# DELETE CATEGORY
@router.delete("/{category_id}")
def delete_category(
    category_id: int,
    db: Session = Depends(get_db)
):
    existing_category = db.query(Category).filter(
        Category.id == category_id
    ).first()

    if existing_category is None:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    # CHECK IF CATEGORY HAS TRANSACTIONS
    associated_transactions = db.query(Transaction).filter(
        Transaction.category_id == category_id
    ).first()

    if associated_transactions:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete category because it has associated transactions"
        )

    db.delete(existing_category)
    db.commit()

    return {
        "message": "Category deleted successfully",
        "id": category_id
    }
