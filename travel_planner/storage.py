from typing import Optional

try:
    from supabase import create_client
    from postgrest.exceptions import APIError
    from httpx import HTTPError
except ImportError:
    create_client = None
    class _UnavailableDependencyError(Exception):
        pass

    APIError = HTTPError = _UnavailableDependencyError


class SupabaseNotConfigured(RuntimeError):
    pass


class SupabaseConnectionError(RuntimeError):
    pass


class SupabaseTableNotConfigured(SupabaseConnectionError):
    pass


def check_supabase_connection(
    supabase_url: Optional[str], publishable_key: Optional[str]
) -> None:
    """Verify Supabase REST access with a read-only query and a publishable key."""
    if not supabase_url or not publishable_key:
        raise SupabaseNotConfigured(
            "Set SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY to check Supabase."
        )
    if publishable_key.startswith("sb_secret_"):
        raise SupabaseNotConfigured(
            "A Supabase secret key cannot be used for this check. "
            "Use a publishable key instead."
        )
    if create_client is None:
        raise SupabaseNotConfigured("The supabase Python package is not installed.")

    client = create_client(supabase_url, publishable_key)
    try:
        client.table("preference_summaries").select("id").limit(1).execute()
    except APIError as exc:
        if exc.code == "PGRST205":
            raise SupabaseTableNotConfigured(
                "Supabase is reachable, but the preference_summaries table is not "
                "in its API schema. Apply the included migration to enable this "
                "read-only table check. No data was written."
            ) from exc
        raise SupabaseConnectionError(
            f"Supabase rejected the read-only check: {exc}"
        ) from exc
    except HTTPError as exc:
        raise SupabaseConnectionError(
            "Could not reach Supabase. Check the URL and network connection."
        ) from exc


class PreferenceStore:
    def __init__(self, supabase_url: Optional[str], supabase_key: Optional[str]):
        if not supabase_url or not supabase_key:
            raise SupabaseNotConfigured(
                "SUPABASE_URL and SUPABASE_ANON_KEY are required for cross-session summaries."
            )
        if create_client is None:
            raise SupabaseNotConfigured("The supabase Python package is not installed.")
        self.client = create_client(supabase_url, supabase_key)

    def save_summary(self, user_id: str, summary: str) -> dict:
        return (
            self.client.table("preference_summaries")
            .insert({"user_id": user_id, "summary": summary})
            .execute()
            .data
        )

    def list_summaries(self, user_id: str) -> list[dict]:
        response = (
            self.client.table("preference_summaries")
            .select("id,summary,updated_at")
            .eq("user_id", user_id)
            .order("updated_at", desc=True)
            .execute()
        )
        return response.data or []

    def delete_summary(self, user_id: str, summary_id: str) -> None:
        (
            self.client.table("preference_summaries")
            .delete()
            .eq("id", summary_id)
            .eq("user_id", user_id)
            .execute()
        )
