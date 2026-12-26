
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, extract
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.transaction import Transaction
from app.models.category import Category
from app.schemas.transaction import TransactionCreate, TransactionResponse


router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"]
)


# CREATE
@router.post("/", response_model=TransactionResponse)
def create_transaction(
    transaction: TransactionCreate,
    db: Session = Depends(get_db)
):
    if transaction.category_id is not None:
        category = db.query(Category).filter(
            Category.id == transaction.category_id
        ).first()

        if category is None:
            raise HTTPException(
                status_code=404,
                detail="Category not found"
            )

    new_transaction = Transaction(
        type=transaction.type,
        amount=transaction.amount,
        description=transaction.description,
        transaction_date=transaction.transaction_date,
        currency=transaction.currency,
        category_id=transaction.category_id
    )

    db.add(new_transaction)
    db.commit()
    db.refresh(new_transaction)

    return new_transaction


# READ
@router.get("/", response_model=list[TransactionResponse])
def get_transactions(
    type: str | None = Query(
        default=None,
        pattern="^(income|expense)$"
    ),
    currency: str | None = Query(
        default=None,
        pattern="^(COP|USD)$"
    ),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    db: Session = Depends(get_db)
):

    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=422,
            detail="start_date cannot be later than end_date"
        )

    query = db.query(Transaction)

    if type:
        query = query.filter(Transaction.type == type)

    if currency:
        query = query.filter(Transaction.currency == currency)

    if start_date:
        query = query.filter(
            Transaction.transaction_date >= start_date
        )

    if end_date:
        query = query.filter(
            Transaction.transaction_date <= end_date
        )

    return query.all()


# FINANCIAL SUMMARY
@router.get("/summary")
def get_transaction_summary(
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    currency: str | None = Query(
        default=None,
        pattern="^(COP|USD)$"
    ),
    db: Session = Depends(get_db)
):

    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=422,
            detail="start_date cannot be later than end_date"
        )

    query = db.query(
        Transaction.currency,
        Transaction.type,
        func.sum(Transaction.amount).label("total"),
        func.count(Transaction.id).label("count")
    )

    if start_date:
        query = query.filter(
            Transaction.transaction_date >= start_date
        )

    if end_date:
        query = query.filter(
            Transaction.transaction_date <= end_date
        )

    if currency:
        query = query.filter(
            Transaction.currency == currency
        )

    results = query.group_by(
        Transaction.currency,
        Transaction.type
    ).all()

    summary = {}

    for currency_code, transaction_type, total, count in results:

        if currency_code not in summary:
            summary[currency_code] = {
                "total_income": 0,
                "total_expense": 0,
                "balance": 0,
                "transaction_count": 0
            }

        if transaction_type == "income":
            summary[currency_code]["total_income"] = float(total)

        elif transaction_type == "expense":
            summary[currency_code]["total_expense"] = float(total)

        summary[currency_code]["transaction_count"] += count

    for currency_code in summary:
        summary[currency_code]["balance"] = (
            summary[currency_code]["total_income"]
            - summary[currency_code]["total_expense"]
        )

    return summary



# MONTHLY SUMMARY
@router.get("/monthly-summary")
def get_monthly_summary(
    year: int = Query(..., ge=2000, le=2100),
    db: Session = Depends(get_db)
):

    results = db.query(
        Transaction.currency,
        extract("month", Transaction.transaction_date).label("month"),
        Transaction.type,
        func.sum(Transaction.amount).label("total")
    ).filter(
        extract("year", Transaction.transaction_date) == year
    ).group_by(
        Transaction.currency,
        extract("month", Transaction.transaction_date),
        Transaction.type
    ).order_by(
        Transaction.currency,
        extract("month", Transaction.transaction_date)
    ).all()

    summary = {}

    for currency, month, transaction_type, total in results:

        if currency not in summary:
            summary[currency] = {}

        month_key = f"{year}-{int(month):02d}"

        if month_key not in summary[currency]:
            summary[currency][month_key] = {
                "total_income": 0,
                "total_expense": 0,
                "balance": 0
            }

        if transaction_type == "income":
            summary[currency][month_key]["total_income"] = float(total)

        elif transaction_type == "expense":
            summary[currency][month_key]["total_expense"] = float(total)

    for currency in summary:

        for month in range(1, 13):

            month_key = f"{year}-{month:02d}"

            if month_key not in summary[currency]:
                summary[currency][month_key] = {
                    "total_income": 0,
                    "total_expense": 0,
                    "balance": 0
                }

            summary[currency][month_key]["balance"] = (
                summary[currency][month_key]["total_income"]
                - summary[currency][month_key]["total_expense"]
            )

    return summary


# EXPENSES BY CATEGORY
@router.get("/expenses-by-category")
def get_expenses_by_category(
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    currency: str | None = Query(
        default=None,
        pattern="^(COP|USD)$"
    ),
    db: Session = Depends(get_db)
):

    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=422,
            detail="start_date cannot be later than end_date"
        )

    query = db.query(
        Transaction.currency,
        Transaction.category_id,
        func.coalesce(
            Category.name,
            "Sin categoría"
        ).label("category_name"),
        func.sum(Transaction.amount).label("total"),
        func.count(Transaction.id).label("transaction_count")
    ).outerjoin(
        Category,
        Transaction.category_id == Category.id
    ).filter(
        Transaction.type == "expense"
    )

    if start_date:
        query = query.filter(
            Transaction.transaction_date >= start_date
        )

    if end_date:
        query = query.filter(
            Transaction.transaction_date <= end_date
        )

    if currency:
        query = query.filter(
            Transaction.currency == currency
        )

    results = query.group_by(
        Transaction.currency,
        Transaction.category_id,
        Category.name
    ).order_by(
        Transaction.currency,
        func.sum(Transaction.amount).desc()
    ).all()

    summary = {}

    for currency_code, category_id, category_name, total, count in results:

        if currency_code not in summary:
            summary[currency_code] = []

        summary[currency_code].append({
            "category_id": category_id,
            "category_name": category_name,
            "total": float(total),
            "transaction_count": count
        })

    return summary


# UPDATE
@router.put("/{transaction_id}", response_model=TransactionResponse)
def update_transaction(
    transaction_id: int,
    transaction: TransactionCreate,
    db: Session = Depends(get_db)
):

    existing_transaction = db.query(Transaction).filter(
        Transaction.id == transaction_id
    ).first()

    if existing_transaction is None:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    if transaction.category_id is not None:
        category = db.query(Category).filter(
            Category.id == transaction.category_id
        ).first()

        if category is None:
            raise HTTPException(
                status_code=404,
                detail="Category not found"
            )

    existing_transaction.type = transaction.type
    existing_transaction.amount = transaction.amount
    existing_transaction.description = transaction.description
    existing_transaction.transaction_date = transaction.transaction_date
    existing_transaction.currency = transaction.currency
    existing_transaction.category_id = transaction.category_id

    db.commit()
    db.refresh(existing_transaction)

    return existing_transaction


# DELETE
@router.delete("/{transaction_id}")
def delete_transaction(
    transaction_id: int,
    db: Session = Depends(get_db)
):

    existing_transaction = db.query(Transaction).filter(
        Transaction.id == transaction_id
    ).first()

    if existing_transaction is None:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    db.delete(existing_transaction)
    db.commit()

    return {
        "message": "Transaction deleted successfully",
        "id": transaction_id
    }
