import os

import pytest

from travel_planner.provider import FixtureProvider, ProviderUnavailableError
from travel_planner.storage import PreferenceStore, SupabaseNotConfigured


def test_fixture_is_not_used_without_explicit_environment(monkeypatch):
    monkeypatch.delenv("USE_TEST_FIXTURE", raising=False)
    with pytest.raises(ProviderUnavailableError):
        FixtureProvider().search(
            type("R", (), {})()
        )


def test_supabase_storage_requires_configuration():
    with pytest.raises(SupabaseNotConfigured):
        PreferenceStore(None, None)
