from dataclasses import dataclass

from travel_planner.models import Journey, RouteOption


def rank_routes_by_estimated_duration(routes: list[RouteOption]) -> list[RouteOption]:
    """Sort generated alternatives by their estimated duration, fastest first."""
    return sorted(
        routes,
        key=lambda route: (route.estimated_duration_hours, route.route_name.casefold()),
    )


@dataclass(frozen=True)
class RankedJourney:
    journey: Journey
    score: float
    explanation: str


def _normalized(value: float | int | None, known_values: list[float | int]) -> float:
    if value is None:
        return 1.0
    lowest = min(known_values)
    highest = max(known_values)
    if lowest == highest:
        return 0.0
    return (value - lowest) / (highest - lowest)


def rank_journeys(
    journeys: list[Journey],
    fare_priority: int = 100,
    transfer_priority: int = 100,
    budget_inr: float | None = None,
) -> list[RankedJourney]:
    """Rank by weighted normalized fare and transfers; unknowns score last."""
    if not journeys:
        return []

    fare_priority = min(100, max(0, fare_priority))
    transfer_priority = min(100, max(0, transfer_priority))
    priority_total = fare_priority + transfer_priority
    if priority_total == 0:
        fare_weight = transfer_weight = 0.5
    else:
        fare_weight = fare_priority / priority_total
        transfer_weight = transfer_priority / priority_total

    known_fares = [journey.fare_inr for journey in journeys if journey.fare_inr is not None]
    known_transfers = [
        journey.transfers for journey in journeys if journey.transfers is not None
    ]

    def metrics(journey: Journey) -> tuple[float, int]:
        fare_score = _normalized(journey.fare_inr, known_fares) if known_fares else 1.0
        transfer_score = (
            _normalized(journey.transfers, known_transfers) if known_transfers else 1.0
        )
        score = fare_weight * fare_score + transfer_weight * transfer_score

        if budget_inr is None:
            budget_rank = 0
        elif journey.fare_inr is None:
            budget_rank = 1
        else:
            budget_rank = 2 if journey.fare_inr > budget_inr else 0

        return score, budget_rank

    ordered = sorted(
        journeys,
        key=lambda journey: (
            metrics(journey)[1],
            metrics(journey)[0],
            float("inf") if journey.fare_inr is None else journey.fare_inr,
            float("inf") if journey.transfers is None else journey.transfers,
            float("inf") if journey.duration_minutes is None else journey.duration_minutes,
            journey.id,
        ),
    )
    results: list[RankedJourney] = []
    for journey in ordered:
        score, budget_rank = metrics(journey)
        fare_text = "fare unknown" if journey.fare_inr is None else f"fare ₹{journey.fare_inr:,.0f}"
        transfer_text = "transfers unknown" if journey.transfers is None else f"{journey.transfers} transfer(s)"
        if budget_inr is None:
            budget_text = ""
        elif budget_rank == 1:
            budget_text = "fare unknown against budget"
        elif budget_rank == 0:
            budget_text = "within budget"
        else:
            budget_text = "over budget"
        details = "; ".join(
            part
            for part in (
                f"score {score:.3f} (lower is better)",
                budget_text,
                fare_text,
                transfer_text,
                f"data: {journey.data_source} ({journey.data_freshness})",
            )
            if part
        )
        results.append(
            RankedJourney(
                journey,
                score,
                f"{details}.",
            )
        )
    return results
