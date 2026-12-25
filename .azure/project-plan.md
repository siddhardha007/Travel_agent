# Personalized Bus Travel Planner

## Goal

Build a web app for planning bus trips in India. The MVP generates multiple
plausible route itineraries from the LLM's general knowledge and identifies the
route with the shortest estimated travel time. It does not use live bus data.

## Approved choices

- **Web UI:** Streamlit.
- **Application/backend logic:** Python in the Streamlit application; no separate
  API service in the MVP.
- **Conversational LLM:** Groq API, called through LangChain.
- **Preference memory:** LangChain summary memory, scoped to the active session.
- **Database:** Supabase PostgreSQL.
- **Initial market:** India.
- **Route priority:** Shortest estimated end-to-end travel time; transfer counts
  are estimates.
- **Memory policy:** Keep summary memory only for the active session. Do not save
  summaries or full chat histories between sessions in the MVP.

## MVP scope

1. Collect origin, destination, travel date, passenger count, and relevant
   constraints.
2. Generate multiple plausible bus-route corridors using the LLM's general
   knowledge, without fetching schedules, fares, traffic, or availability.
3. Provide an approximate end-to-end duration and transfer estimate for each
   route, with assumptions and uncertainties clearly stated.
4. Sort the options deterministically by estimated duration and identify the
   shortest estimate as the fastest suggested option.
5. Provide conversational help for trip questions and itinerary changes, while
   distinguishing estimates from verified facts.
6. Offer a control to clear session memory.

## Proposed architecture

- **Streamlit presentation:** Trip form, multiple route alternatives, estimated
  time comparison, fastest-estimate highlight, and session-memory reset control.
- **Python planning modules:** Validate requests and response schemas, sort
  generated route options by estimated duration, and orchestrate LLM calls.
- **LangChain and Groq:** Use Groq for route suggestions and conversational
  assistance with session-scoped LangChain summary memory. Keep sorting and
  validation deterministic in Python. Keep credentials in environment-specific
  secret storage; never include API keys in source code.
- **Supabase PostgreSQL:** Selected for a future persistence stage. Do not store
  personal data until account authentication and user-scoped access policies
  have been designed and enabled.

## Data and privacy

- Keep LangChain memory in the active Streamlit session only, with a clear
  session reset control.
- Do not store chat transcripts, preference summaries, profiles, or trips in
  Supabase in the MVP.
- Before adding persistence, decide on authentication, retention, and deletion
  behavior, then enforce Supabase row-level security.
- Store Groq and Supabase credentials outside the repository.
- Decide hosting and data-residency details before a deployed release.

## Delivery phases

1. **Application foundation:** Set up the Streamlit app, Python modules,
   configuration, and explicit model/configuration error reporting.
2. **Route generation:** Ask Groq for multiple distinct bus-route corridors
   with approximate duration, transfers, and uncertainty notes. Validate the
   response schema and reject incomplete outputs.
3. **Fastest-estimate comparison:** Sort generated options by estimated time
   in Python and explain that the shortest estimate is not a verified fastest
   live service.
4. **Assistant and memory:** Integrate LangChain summary memory with Groq for
   trip follow-ups. Keep it session-scoped and provide a clear reset control.
5. **Verification and release:** Test route ordering, invalid model outputs,
   privacy controls, and clear error behavior; then choose deployment and
   configure secrets outside source control.

## MVP acceptance criteria

- A traveler can submit a trip request and receive multiple distinct route
  itineraries with approximate durations and assumptions.
- The route with the shortest model estimate is highlighted; ties and sorting
  behavior are deterministic.
- The UI clearly states that routes and durations are not live or verified.
- Groq output is schema-validated; it does not claim live schedules, fares,
  operators, or availability.
- Chat and preference summaries are not persisted; travelers can clear their
  active session memory.
- Model or configuration failures are communicated clearly without
  presenting fabricated successful results.

## Decisions intentionally left open

- Whether to add accounts and cross-session preference memory in a later
  release.
- Hosting platform, deployment region, and preference-summary retention period.
- Whether live data, booking links, or booking integrations should be added in
  a later release.
