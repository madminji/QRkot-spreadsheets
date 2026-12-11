from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.core.constants import MIN_AMOUNT


class DonationCreate(BaseModel):
    full_amount: int = Field(..., gt=MIN_AMOUNT)
    comment: Optional[str] = None

    model_config = ConfigDict(extra='forbid')


class DonationDB(DonationCreate):
    id: int
    create_date: datetime
    model_config = ConfigDict(from_attributes=True)


class DonationFullInfoDB(DonationDB):
    invested_amount: int
    fully_invested: bool
    close_date: Optional[datetime] = None
    user_id: int
