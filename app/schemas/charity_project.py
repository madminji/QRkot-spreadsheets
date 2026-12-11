from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.core.constants import (DESCRIPTION_MIN_LENGTH, MIN_AMOUNT,
                                NAME_MAX_LENGTH, NAME_MIN_LENGTH)


class CharityProjectCreate(BaseModel):
    name: str = Field(
        ...,
        min_length=NAME_MIN_LENGTH,
        max_length=NAME_MAX_LENGTH
    )
    description: str = Field(..., min_length=DESCRIPTION_MIN_LENGTH)
    full_amount: int = Field(..., gt=MIN_AMOUNT)

    model_config = ConfigDict(extra='forbid')


class CharityProjectUpdate(BaseModel):
    name: Optional[str] = Field(
        None,
        min_length=NAME_MIN_LENGTH,
        max_length=NAME_MAX_LENGTH
    )
    description: Optional[str] = Field(None, min_length=DESCRIPTION_MIN_LENGTH)
    full_amount: Optional[int] = Field(None, gt=MIN_AMOUNT)

    model_config = ConfigDict(extra='forbid')


class CharityProjectDB(CharityProjectCreate):
    id: int
    invested_amount: int
    fully_invested: bool
    create_date: datetime
    close_date: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
