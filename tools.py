from langchain_core.tools import Tool, tool
from typing import Dict, List
from datetime import date

@tool
def search_flights(origin: str, destination: str, departure_date: date, passangers: int = 1) -> List[Dict]:
    """Mock search Flights tools"""
    
    return [
        {"id": 1, "airline": "Delta", "price": 200, "depart_time": "2025-10-15 10:00", "arrive_time": "2025-10-15 12:00"},
        {"id": 2, "airline": "United", "price": 180, "depart_time": "2025-10-15 14:00", "arrive_time": "2025-10-15 16:00"}
    ]

@tool
def book_flight(flight_id: int, price: int = 0) -> Dict:
    """Mock booking for a flight."""
    return {"booking_id": f"FL{flight_id}-2025", "status": "confirmed", "total_price": price}

@tool 
def search_trains(origin: str, destination: str, departure_date: date, passangers: int = 1) -> List[Dict]:
    """Mock searching train"""
    return [
        {"id": 1, "operator": "Amtrak", "price": 80, "depart_time": "2025-10-15 09:00", "arrive_time": "2025-10-15 13:00"},
        {"id": 2, "operator": "Metro-North", "price": 60, "depart_time": "2025-10-15 11:00", "arrive_time": "2025-10-15 14:00"}
    ]

@tool
def book_train(train_id: int, price: int = 0) -> Dict:
    """Mock booking for a train."""
    return {"booking_id": f"TR{train_id}-2025", "status": "confirmed", "total_price": price}

@tool
def search_buses(origin: str, destination: str, departure_date: date, passangers: int = 1) -> List[Dict]:
    """Mock search for buses."""
    return [
        {"id": 1, "operator": "Greyhound", "price": 50, "depart_time": "2025-10-15 08:00", "arrive_time": "2025-10-15 15:00"},
        {"id": 2, "operator": "FlixBus", "price": 45, "depart_time": "2025-10-15 12:00", "arrive_time": "2025-10-15 19:00"}
    ]

@tool
def book_bus(bus_id: int, price: int = 0) -> Dict:
    """Mock booking for a bus."""
    return {"booking_id": f"BS{bus_id}-2025", "status": "confirmed", "total_price": price}

@tool
def search_hotels(location: str, check_in_date: date, check_out_date: date, rooms: int = 1, guests: int = 2) -> List[Dict]:
    """Mock search for hotels."""
    return [
        {"id": 1, "name": "Downtown Hotel LA", "price": 150, "rating": 4.5, "nights": 3},
        {"id": 2, "name": "Beach Resort", "price": 200, "rating": 4.8, "nights": 3}
    ]

@tool
def book_hotel(hotel_id: int, price: int = 0, nights: int = 1) -> Dict:
    """Mock booking for a hotel."""
    return {"booking_id": f"HOT{hotel_id}-2025", "status": "confirmed", "total_price": price * nights}

@tool
def search_events(event_type: str, location: str, tickets_needed: int = 1, event_date: date = None) -> List[Dict]:
    """Mock search for events (carnivals, museums, pro nights)."""
    return [
        {"id": 1, "name": "LA Museum Exhibit", "type": "museum", "price": 25, "date": "2025-10-16"},
        {"id": 2, "name": "Halloween Carnival", "type": "carnival", "price": 15, "date": "2025-10-17"}
    ]

@tool
def book_event(event_id: int, price: int = 0, tickets_needed: int = 1) -> Dict:
    """Mock booking for an event."""
    return {"booking_id": f"EVT{event_id}-2025", "status": "confirmed", "total_price": price * tickets_needed}

