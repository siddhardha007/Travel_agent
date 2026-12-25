from datetime import date

import pytest
from pydantic import ValidationError

from travel_planner.models import TripRequest


@pytest.mark.parametrize("place", ["", " ", "A"])
def test_trip_request_requires_a_meaningful_origin(place):
    with pytest.raises(ValidationError, match="city or place name"):
        TripRequest(
            origin=place,
            destination="Jaipur",
            travel_date=date(2026, 12, 25),
            passengers=1,
        )


@pytest.mark.parametrize("place", ["", " ", "B"])
def test_trip_request_requires_a_meaningful_destination(place):
    with pytest.raises(ValidationError, match="city or place name"):
        TripRequest(
            origin="Delhi",
            destination=place,
            travel_date=date(2026, 12, 25),
            passengers=1,
        )


def test_trip_request_normalizes_location_whitespace():
    request = TripRequest(
        origin="  New   Delhi ",
        destination=" Jaipur ",
        travel_date=date(2026, 12, 25),
        passengers=1,
    )

    assert request.origin == "New Delhi"
    assert request.destination == "Jaipur"
