from unittest.mock import Mock

import pytest
from postgrest.exceptions import APIError

import travel_planner.storage as storage
from travel_planner.storage import (
    SupabaseTableNotConfigured,
    SupabaseNotConfigured,
    check_supabase_connection,
)


def test_connection_check_performs_only_limited_id_read(monkeypatch):
    query = Mock()
    client = Mock()
    client.table.return_value.select.return_value.limit.return_value = query
    monkeypatch.setattr(storage, "create_client", Mock(return_value=client))

    check_supabase_connection("https://example.supabase.co", "sb_publishable_test")

    client.table.assert_called_once_with("preference_summaries")
    client.table.return_value.select.assert_called_once_with("id")
    client.table.return_value.select.return_value.limit.assert_called_once_with(1)
    query.execute.assert_called_once_with()
    client.table.return_value.insert.assert_not_called()


def test_connection_check_requires_url_and_publishable_key():
    with pytest.raises(SupabaseNotConfigured):
        check_supabase_connection(None, None)


def test_connection_check_rejects_secret_key(monkeypatch):
    create_client = Mock()
    monkeypatch.setattr(storage, "create_client", create_client)

    with pytest.raises(SupabaseNotConfigured, match="secret key cannot be used"):
        check_supabase_connection("https://example.supabase.co", "sb_secret_do_not_use")

    create_client.assert_not_called()


def test_missing_table_reports_reachable_project_without_writes(monkeypatch):
    query = Mock()
    query.execute.side_effect = APIError(
        {
            "message": "table missing",
            "code": "PGRST205",
            "hint": None,
            "details": None,
        }
    )
    client = Mock()
    client.table.return_value.select.return_value.limit.return_value = query
    monkeypatch.setattr(storage, "create_client", Mock(return_value=client))

    with pytest.raises(SupabaseTableNotConfigured, match="Supabase is reachable"):
        check_supabase_connection("https://example.supabase.co", "sb_publishable_test")
