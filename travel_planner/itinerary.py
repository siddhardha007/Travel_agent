from travel_planner.models import Journey, TripRequest


class Itinerary:
    def __init__(self, summary: str):
        self.summary = summary


def build_itinerary(journey: Journey, request: TripRequest) -> Itinerary:
    departure = journey.departure or "departure time unknown"
    arrival = journey.arrival or "arrival time unknown"
    if journey.fare_inr is None:
        fare = "fare per traveler unknown; total fare unavailable"
    else:
        total_fare = journey.fare_inr * request.passengers
        fare = (
            f"₹{journey.fare_inr:,.2f} per traveler; "
            f"₹{total_fare:,.2f} for {request.passengers} traveler(s)"
        )
    transfer_text = "unknown" if journey.transfers is None else str(journey.transfers)
    summary = (
        f"{request.passengers} traveler(s): {request.origin} → {request.destination} on "
        f"{request.travel_date.isoformat()}.\n"
        f"Bus journey: {departure} to {arrival}. "
        f"Operator: {journey.operator or 'unknown'}; transfers: {transfer_text}; "
        f"fare: {fare}. "
        f"Data source: {journey.data_source}; freshness: {journey.data_freshness}. "
        f"Constraints noted: {request.constraints or 'none'}."
    )
    return Itinerary(summary)
