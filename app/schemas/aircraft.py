from typing import Literal

from pydantic import BaseModel, Field


class AircraftCreate(BaseModel):
    registration: str = Field(min_length=1, max_length=20)
    manufacturer: str = Field(min_length=1, max_length=100)
    model: str = Field(min_length=1, max_length=100)
    aircraft_type: Literal["Single Engine", "Multi Engine", "Helicopter", "Jet"]
    engine_type: Literal["Piston", "Turboprop", "Jet"]
