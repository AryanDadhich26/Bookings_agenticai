from typing import TypedDict,Dict,List,Optional
from datetime import date   


class BookingState(TypedDict):
    user_query: str
    parsed_intent: Dict[str, List[dict]]
    search_results: Dict[str, List[dict]]
    confirmed_bookings: Dict[str, bool]
    booking_details: Dict[str, dict]
    error_messages: List[str]
    current_task: Optional[str]
    missing_fields: Dict[str, List[str]]
    validation_results: Dict[str, bool]
    human_input: Dict[str, any]
    # "selected_options": {...}
