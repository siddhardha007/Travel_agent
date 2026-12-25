from datetime import date
from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator


class TripRequest(BaseModel):
    origin: str
    destination: str
    travel_date: date
    passengers: int = Field(ge=1, le=10)
    budget_inr: float = Field(default=0, ge=0)
    constraints: str = ""
    fare_priority: int = Field(default=100, ge=0, le=100)
    transfer_priority: int = Field(default=100, ge=0, le=100)

    @field_validator("origin", "destination")
    @classmethod
    def clean_place(cls, value: Any) -> str:
        if not isinstance(value, str):
            raise ValueError("Enter a city or place name with at least 2 characters.")
        value = " ".join(value.strip().split())
        if len(value) < 2:
            raise ValueError("Enter a city or place name with at least 2 characters.")
        return value


class Journey(BaseModel):
    id: str
    operator: Optional[str] = None
    origin: str
    destination: str
    departure: Optional[str] = None
    arrival: Optional[str] = None
    duration_minutes: Optional[int] = None
    fare_inr: Optional[float] = None
    transfers: Optional[int] = None
    data_source: str
    data_freshness: str
    is_test_fixture: bool = False

    @property
    def duration_text(self) -> str:
        if self.duration_minutes is None:
            return "Unknown"
        hours, minutes = divmod(self.duration_minutes, 60)
        return f"{hours}h {minutes}m" if hours else f"{minutes}m"


class RouteOption(BaseModel):
    route_name: str = Field(min_length=2)
    legs: list[str] = Field(min_length=1, max_length=8)
    estimated_duration_hours: float = Field(gt=0, le=240)
    transfers: int = Field(ge=0, le=10)
    why_choose: str = Field(min_length=2)
    assumptions: list[str] = Field(default_factory=list, max_length=8)


class TripPlan(BaseModel):
    routes: list[RouteOption] = Field(min_length=2, max_length=4)
