
from fastapi import FastAPI, HTTPException
from sqlalchemy import text

from app.core.config import settings
from app.core.database import engine 

from app.models.transaction import Transaction
from app.models.category import Category
from app.core.database import Base, engine 

from app.routers.transactions import router as transactions_router
from app.routers.categories import router as categories_router
from app.models.category import Category
from app.core.default_categories import DEFAULT_CATEGORIES

Base.metadata.create_all(bind=engine)

# CREATE DEFAULT CATEGORIES
from app.core.database import SessionLocal

db = SessionLocal()

try:
    for category_data in DEFAULT_CATEGORIES:

        existing_category = db.query(Category).filter(
            Category.name == category_data["name"]
        ).first()

        if existing_category is None:
            new_category = Category(
                name=category_data["name"],
                description=category_data["description"],
                is_default=True
            )

            db.add(new_category)

        else: 
            existing_category.is_default = True

    db.commit()

finally:
    db.close()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Backend API for Personal Finance Mobile"
) 
app.include_router(transactions_router)
app.include_router(categories_router)


@app.get("/")
def home():
    return {
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "message": "Welcome to Personal Finance API"
    }


@app.get("/health")
def health_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected"
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )
