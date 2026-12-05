
from pydantic import BaseModel, Field
from typing import Any, Optional


class ChurnInput(BaseModel):
    customer_id: Optional[int] = None
    age: int
    gender: str
    subscription_type: str
    watch_hours: float
    last_login_days: int
    region: str
    device: str
    monthly_fee: float
    payment_method: str
    number_of_profiles: int
    avg_watch_time_per_day: float
    favorite_genre: str
    flag_watchtime_gt24: Any
    is_bad_watchtime: int


class BatchChurnInput(BaseModel):
    customers: list[ChurnInput] = Field(min_length=1)
