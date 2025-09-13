from datetime import date
from typing import Optional
from pydantic import BaseModel, Field

class FlightParams(BaseModel):
    origin: str = Field(..., description="The origin city or airport code")
    destination: str = Field(..., description="The destination city or airport code")
    departure_date: date = Field(..., description="Departure Date")
    return_date: Optional[date] = Field(default=None, description="Specific date")
    passangers: int = Field(default=1, ge=1, description="Number of passangers")

class TrainParams(BaseModel):
    origin: str = Field(..., description="The origin city or station name")
    destination: str = Field(..., description="The destination city or station name")
    departure_date: date = Field(..., description="Departure Date of train")
    passangers: int = Field(default=1, ge=1, description="Number of passangers")

class BusParams(BaseModel):
    origin: str = Field(..., description="The origin city or station name")
    destination: str = Field(..., description="The destination city or station name")
    departure_date: date = Field(..., description="Departure Date from bus")
    passangers: int = Field(default=1, ge=1, description="Number of passangers")

class HotelParams(BaseModel):
    location: str = Field(..., description="City or area for hotel")
    check_in_date: date = Field(..., description="Check-in date")
    check_out_date: date = Field(..., description="Check-out date")
    rooms: int = Field(default=1, ge=1, description="Number of rooms")
    guests: int = Field(default=2, ge=1, description="Number of guests")

class EventParams(BaseModel):
    event_type: str = Field(..., description="Type of event, e.g., 'carnival', 'museum', 'pro night'")
    event_date: Optional[date] = Field(default=None, description="Specific date")
    location: str = Field(..., description="City or venue")
    tickets_needed: int = Field(default=1, ge=1, description="Number of tickets")
