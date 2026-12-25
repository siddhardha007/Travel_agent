# Personalized Bus Travel Planner

Streamlit application for LLM-generated India bus itinerary alternatives.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

On Windows, activate with `.venv\Scripts\activate`.

## Configuration

Create a local `.env` file, or set these values as environment variables or
Streamlit secrets:

- `GROQ_API_KEY`: required for route suggestions and conversational assistance.
- `GROQ_MODEL`: optional model name.

The app generates multiple route corridor ideas from the LLM's general
geographic knowledge and sorts them by estimated duration. It does not fetch
live bus schedules, services, fares, traffic, or availability. Treat every
route and duration as unverified and confirm it with a transport provider
before travel.

## Memory and database

LangChain summary memory is scoped to the active Streamlit session and can be
cleared from the sidebar. Full chat history and summaries are not persisted.
The sidebar has a read-only Supabase connection check. Configure `SUPABASE_URL`
and `SUPABASE_PUBLISHABLE_KEY` in `.env` (the legacy `SUPABASE_ANON_KEY` name is
also accepted). Apply `supabase/migrations/*.sql` first; the check reads only
the `id` column of one row from the preference table and does not save data.
If the table is missing, the UI reports that Supabase is reachable and the
migration has not been applied. Never use or expose `SUPABASE_SECRET_KEY` in
the app. Persistent user data remains disabled until authentication and
row-level security are implemented.

## Tests

```bash
pytest -q
```
