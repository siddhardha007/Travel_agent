# Integration Plan

This is a single-process Streamlit application, not an API service.

- Run: `streamlit run app.py`
- Python modules: `travel_planner/`
- Route generation: `travel_planner/llm.py`, Groq through LangChain with a
  validated `TripPlan` response
- Estimated-time sorting: `travel_planner/ranking.py`
- Transit-data behavior: no live bus schedule, fare, traffic, or availability
  source is queried; generated alternatives are explicitly unverified estimates
- Session memory: `travel_planner/memory.py`, LangChain summary memory scoped to
  the active Streamlit session
- Supabase PostgreSQL: selected for a future persistence stage; not used until
  authentication and row-level security are designed and enabled
- Environment: local `.env` or environment variables; never commit `.env`
- Database requirement: no seed data
- Privacy requirement: do not persist chat or preference summaries in the MVP;
  provide a control to clear session memory
