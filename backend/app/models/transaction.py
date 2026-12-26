
from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    Date,
    ForeignKey
)

from sqlalchemy.orm import relationship

from app.core.database import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)

    type = Column(String(10), nullable=False)

    amount = Column(Numeric(12, 2), nullable=False)

    description = Column(String(255), nullable=True)

    transaction_date = Column(Date, nullable=False)

    currency = Column(String(3), default="COP", nullable=False)

    category_id = Column(
        Integer,
        ForeignKey("categories.id"),
        nullable=True
    )

    category = relationship(
        "Category",
        back_populates="transactions"
    )

    @property
    def category_name(self):
     return self.category.name if self.category else None
