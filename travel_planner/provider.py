import os
from typing import Protocol

from travel_planner.models import Journey, TripRequest


class ProviderUnavailableError(RuntimeError):
    """Raised when no licensed provider or usable journey data is available."""


class BusProvider(Protocol):
    def search(self, request: TripRequest) -> list[Journey]:
        """Return provider journeys, never fabricated or estimated schedules."""


class FixtureProvider:
    """Clearly labeled representative test data used only for development."""

    def search(self, request: TripRequest) -> list[Journey]:
        if os.getenv("USE_TEST_FIXTURE", "false").lower() != "true":
            raise ProviderUnavailableError(
                "Test fixtures are disabled. Set USE_TEST_FIXTURE=true only for local testing."
            )
        return [
            Journey(
                id="fixture-direct",
                operator="TEST OPERATOR",
                origin=request.origin,
                destination=request.destination,
                departure="09:00 (fixture)",
                arrival="13:00 (fixture)",
                duration_minutes=240,
                fare_inr=520,
                transfers=0,
                data_source="Local test fixture",
                data_freshness="Not live",
                is_test_fixture=True,
            ),
            Journey(
                id="fixture-cheaper-transfer",
                operator="TEST OPERATOR",
                origin=request.origin,
                destination=request.destination,
                departure="08:30 (fixture)",
                arrival="13:45 (fixture)",
                duration_minutes=315,
                fare_inr=390,
                transfers=1,
                data_source="Local test fixture",
                data_freshness="Not live",
                is_test_fixture=True,
            ),
            Journey(
                id="fixture-unknown-fare",
                operator="TEST OPERATOR",
                origin=request.origin,
                destination=request.destination,
                departure="Unknown",
                arrival="Unknown",
                duration_minutes=None,
                fare_inr=None,
                transfers=None,
                data_source="Local test fixture",
                data_freshness="Not live",
                is_test_fixture=True,
            ),
        ]


class ProviderRegistry:
    @staticmethod
    def from_environment() -> BusProvider:
        provider = os.getenv("BUS_PROVIDER", "").strip()
        if not provider:
            if os.getenv("USE_TEST_FIXTURE", "false").lower() == "true":
                return FixtureProvider()
            raise ProviderUnavailableError(
                "Live bus search is unavailable: no licensed India provider is configured. "
                "Set BUS_PROVIDER to an implemented licensed adapter, or USE_TEST_FIXTURE=true "
                "for clearly labeled local test data."
            )
        if provider.lower() == "fixture":
            return FixtureProvider()
        raise ProviderUnavailableError(
            f"Bus provider '{provider}' is not implemented. "
            "No live data was fetched, so no journeys can be shown."
        )
