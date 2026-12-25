import pytest

from travel_planner.models import RouteOption
from travel_planner.ranking import rank_routes_by_estimated_duration


def route(name, hours):
    return RouteOption(
        route_name=name,
        legs=[name],
        estimated_duration_hours=hours,
        transfers=0,
        why_choose="Test route",
    )


def test_route_options_are_sorted_by_estimated_time():
    ranked = rank_routes_by_estimated_duration(
        [route("long route", 12), route("fast route", 8), route("mid route", 10)]
    )

    assert [item.route_name for item in ranked] == [
        "fast route",
        "mid route",
        "long route",
    ]


def test_route_options_use_name_to_break_duration_ties():
    ranked = rank_routes_by_estimated_duration(
        [route("Z route", 8), route("A route", 8)]
    )

    assert [item.route_name for item in ranked] == ["A route", "Z route"]


def test_route_option_rejects_non_positive_duration():
    with pytest.raises(ValueError):
        route("invalid route", 0)
