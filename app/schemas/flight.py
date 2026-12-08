from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class FlightCreate(BaseModel):

    aircraft_id: int

    flight_date: date

    departure_airport: str = Field(min_length=3, max_length=10)

    arrival_airport: str = Field(min_length=3, max_length=10)

    flight_time: float = Field(gt=0, le=24)

    landings: int = Field(ge=0, le=100)

    day_night: Literal["Day", "Night", "Day/Night"]

    remarks: str | None = None


class FlightResponse(BaseModel):

    flight_id: int

    owner_id: int

    aircraft_id: int

    flight_date: date

    departure_airport: str

    arrival_airport: str

    flight_time: float

    landings: int

    day_night: str

    remarks: str | None

    model_config = ConfigDict(from_attributes=True)


class FlightListResponse(BaseModel):

    page: int

    size: int

    total_flights: int

    returned: int

    flights: list[FlightResponse]
