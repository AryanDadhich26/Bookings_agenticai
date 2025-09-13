from typing import Dict, List, Any
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from state import BookingState
from schema import FlightParams, TrainParams, BusParams, HotelParams, EventParams  # Fixed import
from tools import (
    search_flights, book_flight, search_trains, book_train, search_buses, book_bus, 
    search_hotels, book_hotel, search_events, book_event
)
from datetime import date, datetime

def mock_parse_query(query: str) -> Dict:
    parsed = {}
    query_lower = query.lower()
    
    if "flight" in query_lower:
        parsed["flight"] = [{"origin": "NYC" if "nyc" in query_lower else "Unknown",
                           "destination": "LA" if "la" in query_lower else "Unknown", 
                           "departure_date": datetime(2025, 10, 15).date() if "2025-10-15" in query else None,
                           "passengers": 1}]  # Fixed typo: passengers
    if "train" in query_lower:
        parsed["train"] = [{"origin": "NYC", "destination": "Boston", "departure_date": datetime(2025, 10, 15).date(), "passengers": 1}]
    if "bus" in query_lower:
        parsed["bus"] = [{"origin": "NYC", "destination": "Boston", "departure_date": datetime(2025, 10, 15).date(), "passengers": 1}]
    if "hotel" in query_lower:
        parsed["hotel"] = [{"location": "LA", "check_in_date": datetime(2025, 10, 15).date(), "check_out_date": datetime(2025, 10, 18).date(), "rooms": 1, "guests": 2}]
    if any(x in query_lower for x in ["event", "carnival", "museum", "pro night"]):
        parsed["event"] = [{"event_type": "museum", "date": datetime(2025, 10, 16).date(), "location": "LA", "tickets_needed": 1}]
    return parsed

def parse_query_node(state: BookingState) -> BookingState:
    state["parsed_intent"] = mock_parse_query(state["user_query"])
    if "human_input" not in state:
        state["human_input"] = {}
    return state

def validation_node(state: BookingState) -> BookingState:
    missing = {}
    valid = {}
    current_date = datetime(2025, 9, 13).date()
    for booking_type, items in state["parsed_intent"].items():
        if not items: continue
        item = items[0]
        try:
            if booking_type == "flight":
                params = FlightParams(**item)
                if params.departure_date < current_date: raise ValueError("Past date")
            elif booking_type == "train":
                params = TrainParams(**item)
                if params.departure_date < current_date: raise ValueError("Past date")
            elif booking_type == "bus":
                params = BusParams(**item)
                if params.departure_date < current_date: raise ValueError("Past date")
            elif booking_type == "hotel":
                params = HotelParams(**item)
                if params.check_in_date < current_date or params.check_out_date <= params.check_in_date: raise ValueError("Invalid dates")
            elif booking_type == "event":
                params = EventParams(**item)
            valid[booking_type] = True
        except ValueError as e:
            missing[booking_type] = [str(e)] if "Past date" in str(e) or "Invalid dates" in str(e) else ["Required fields missing"]
            valid[booking_type] = False
    state["missing_fields"] = missing
    state["validation_results"] = valid
    return state

def intent_router(state: BookingState) -> str:
    valid_types = [typ for typ in ["flight", "train", "bus", "hotel", "event"] if state["validation_results"].get(typ, False)]
    if not valid_types:
        return "error_handler"
    state["current_task"] = "multi_search" if len(valid_types) > 1 else valid_types[0]
    return "search_all"  # Enhanced for multi

def search_all_node(state: BookingState) -> BookingState:
    # Parallel searches for all valid types
    for typ in ["flight", "train", "bus", "hotel", "event"]:
        if state["validation_results"].get(typ):
            data = state["parsed_intent"][typ][0]
            if typ == "flight":
                state["search_results"][typ] = search_flights.invoke(data)
            elif typ == "train":
                state["search_results"][typ] = search_trains.invoke(data)
            elif typ == "bus":
                state["search_results"][typ] = search_buses.invoke(data)
            elif typ == "hotel":
                state["search_results"][typ] = search_hotels.invoke(data)
            elif typ == "event":
                state["search_results"][typ] = search_events.invoke(data)
    return state

def present_options_node(state: BookingState) -> BookingState:
    state["current_task"] = "select_options"
    return state

def user_selection_node(state: BookingState) -> BookingState:
    # Awaits human_input["selected_options"]
    state["human_input"]["selected_options"] = state["human_input"].get("selected_options", {})
    return state

def granular_confirmation_node(state: BookingState) -> BookingState:
    state["confirmed_bookings"] = state["human_input"].get("confirmations", {})
    state["current_task"] = "book"
    return state

def booking_router(state: BookingState) -> str:
    confirmed = state["confirmed_bookings"]
    for typ in ["flight", "train", "bus", "hotel", "event"]:
        if confirmed.get(typ, False):
            return f"{typ}_booking"
    return "confirmation_output"

def flight_booking_node(state: BookingState) -> BookingState:
    if state["confirmed_bookings"].get("flight", False):
        selected = state["human_input"].get("selected_options", {}).get("flight", state["search_results"]["flight"][0])
        state["booking_details"]["flight"] = book_flight.invoke(selected["id"], selected)
    return state

# Similar for others (train, bus, hotel, event) - abbreviated for brevity
def train_booking_node(state: BookingState) -> BookingState:
    if state["confirmed_bookings"].get("train", False):
        selected = state["human_input"].get("selected_options", {}).get("train", state["search_results"]["train"][0])
        state["booking_details"]["train"] = book_train.invoke(selected["id"], selected)
    return state

def bus_booking_node(state: BookingState) -> BookingState:
    if state["confirmed_bookings"].get("bus", False):
        selected = state["human_input"].get("selected_options", {}).get("bus", state["search_results"]["bus"][0])
        state["booking_details"]["bus"] = book_bus.invoke(selected["id"], selected)
    return state

def hotel_booking_node(state: BookingState) -> BookingState:
    if state["confirmed_bookings"].get("hotel", False):
        selected = state["human_input"].get("selected_options", {}).get("hotel", state["search_results"]["hotel"][0])
        state["booking_details"]["hotel"] = book_hotel.invoke(selected["id"], selected)
    return state

def event_booking_node(state: BookingState) -> BookingState:
    if state["confirmed_bookings"].get("event", False):
        selected = state["human_input"].get("selected_options", {}).get("event", state["search_results"]["event"][0])
        state["booking_details"]["event"] = book_event.invoke(selected["id"], selected)
    return state

def confirmation_output_node(state: BookingState) -> BookingState:
    if not state["booking_details"]:
        state["error_messages"].append("No bookings confirmed.")
    state["current_task"] = None
    return state

def error_handler_node(state: BookingState) -> BookingState:
    if state["missing_fields"]:
        state["error_messages"].append("Please provide missing info.")
    state["current_task"] = "error"
    return state

def build_graph():
    workflow = StateGraph(BookingState)
    
    # Add nodes
    workflow.add_node("parse_query", parse_query_node)
    workflow.add_node("validation", validation_node)
    workflow.add_node("search_all", search_all_node)
    workflow.add_node("present_options", present_options_node)
    workflow.add_node("user_selection", user_selection_node)
    workflow.add_node("granular_confirmation", granular_confirmation_node)
    workflow.add_node("flight_booking", flight_booking_node)
    workflow.add_node("train_booking", train_booking_node)
    workflow.add_node("bus_booking", bus_booking_node)
    workflow.add_node("hotel_booking", hotel_booking_node)
    workflow.add_node("event_booking", event_booking_node)
    workflow.add_node("confirmation_output", confirmation_output_node)
    workflow.add_node("error_handler", error_handler_node)
    
    # Edges
    workflow.set_entry_point("parse_query")
    workflow.add_edge("parse_query", "validation")
    workflow.add_conditional_edges("validation", intent_router, {
        "search_all": "search_all",
        "error_handler": "error_handler"
    })
    workflow.add_edge("search_all", "present_options")
    workflow.add_edge("present_options", "user_selection")  # HITL interrupt
    workflow.add_edge("user_selection", "granular_confirmation")  # HITL interrupt
    workflow.add_conditional_edges("granular_confirmation", booking_router, {
        "flight_booking": "flight_booking",
        "train_booking": "train_booking",
        "bus_booking": "bus_booking",
        "hotel_booking": "hotel_booking",
        "event_booking": "event_booking",
        "confirmation_output": "confirmation_output"
    })
    # Chain bookings to output (simplified; in full, fan out all)
    workflow.add_edge("flight_booking", "confirmation_output")
    workflow.add_edge("train_booking", "confirmation_output")
    workflow.add_edge("bus_booking", "confirmation_output")
    workflow.add_edge("hotel_booking", "confirmation_output")
    workflow.add_edge("event_booking", "confirmation_output")
    workflow.add_edge("confirmation_output", END)
    workflow.add_edge("error_handler", END)
    
    app = workflow.compile(checkpointer=MemorySaver())
    return app
