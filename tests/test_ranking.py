from travel_planner.models import Journey
from travel_planner.ranking import rank_journeys


def journey(id, fare=None, transfers=None):
    return Journey(
        id=id,
        origin="Delhi",
        destination="Jaipur",
        fare_inr=fare,
        transfers=transfers,
        data_source="test",
        data_freshness="test",
    )


def test_equal_priorities_balance_fare_and_transfers():
    ranked = rank_journeys(
        [
            journey("expensive-direct", 900, 0),
            journey("cheap-transfer", 400, 1),
            journey("middle-direct", 600, 0),
        ]
    )
    assert ranked[0].journey.id == "middle-direct"
    assert ranked[1].journey.id == "cheap-transfer"
    assert ranked[-1].journey.id == "expensive-direct"


def test_priority_weights_change_the_order():
    journeys = [journey("cheap-transfer", 400, 1), journey("expensive-direct", 800, 0)]

    fare_first = rank_journeys(journeys, fare_priority=100, transfer_priority=0)
    transfers_first = rank_journeys(journeys, fare_priority=0, transfer_priority=100)

    assert fare_first[0].journey.id == "cheap-transfer"
    assert transfers_first[0].journey.id == "expensive-direct"


def test_under_budget_journey_ranks_before_over_budget_journey():
    ranked = rank_journeys(
        [journey("over-budget-direct", 900, 0), journey("within-budget", 600, 1)],
        fare_priority=0,
        transfer_priority=100,
        budget_inr=700,
    )

    assert ranked[0].journey.id == "within-budget"
    assert "over budget" in ranked[1].explanation


def test_unknown_values_are_not_treated_as_zero():
    ranked = rank_journeys(
        [journey("unknown", None, None), journey("known", 500, 1)]
    )
    assert ranked[-1].journey.id == "unknown"


def test_same_inputs_are_deterministic():
    journeys = [journey("b", 700, 1), journey("a", 700, 0)]
    first = [r.journey.id for r in rank_journeys(journeys)]
    second = [r.journey.id for r in rank_journeys(journeys)]
    assert first == second
