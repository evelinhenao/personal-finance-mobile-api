
from pydantic import BaseModel, Field, ConfigDict


class CategoryCreate(BaseModel):
    name: str = Field(
        min_length=2,
        max_length=100
    )

    description: str | None = Field(
        default=None,
        max_length=255
    )


class CategoryResponse(CategoryCreate):
    id: int
    is_default: bool

    model_config = ConfigDict(from_attributes=True)
