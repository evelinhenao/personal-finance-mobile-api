
from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    field_validator
)


SUPPORTED_CURRENCIES = {"COP", "USD"}


class TransactionCreate(BaseModel):

    type: Literal["income", "expense"]

    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )

    description: str | None = Field(
        default=None,
        max_length=150
    )

    transaction_date: date

    currency: str = Field(
        default="COP",
        min_length=3,
        max_length=3,
        pattern=r"^[A-Z]{3}$"
    )

    category_id: int | None = Field(
        default=None,
        gt=0
    )

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value):
        if value not in SUPPORTED_CURRENCIES:
            raise ValueError("Unsupported currency")
        return value


class TransactionResponse(TransactionCreate):

    id: int

    category_name: str | None = None

    model_config = ConfigDict(from_attributes=True)
