from datetime import date

from travel_planner.itinerary import build_itinerary
from travel_planner.models import Journey, TripRequest


def test_itinerary_shows_total_fare_without_inventing_transfer_legs():
    request = TripRequest(
        origin="Delhi",
        destination="Jaipur",
        travel_date=date(2026, 12, 25),
        passengers=2,
        budget_inr=2000,
    )
    journey = Journey(
        id="test-journey",
        origin="Delhi",
        destination="Jaipur",
        departure="09:00",
        arrival="13:00",
        fare_inr=520,
        transfers=1,
        data_source="test",
        data_freshness="test",
    )

    itinerary = build_itinerary(journey, request)

    assert "₹520.00 per traveler" in itinerary.summary
    assert "₹1,040.00 for 2 traveler(s)" in itinerary.summary
    assert "Bus journey: 09:00 to 13:00" in itinerary.summary
    assert "transfers: 1" in itinerary.summary
    assert "Leg 1" not in itinerary.summary
