import os
from datetime import date

import streamlit as st
from dotenv import load_dotenv

from groq import APIError

from travel_planner.llm import GroqAssistant, RoutePlanError
from travel_planner.models import TripRequest
from travel_planner.storage import (
    SupabaseConnectionError,
    SupabaseNotConfigured,
    SupabaseTableNotConfigured,
    check_supabase_connection,
)

load_dotenv()

st.set_page_config(page_title="India Bus Travel Planner", page_icon="🚌", layout="wide")
st.title("Personalized Bus Travel Planner")
st.caption("India · LLM-generated bus route alternatives · No live schedules or availability")


def get_assistant():
    if "assistant" not in st.session_state:
        st.session_state.assistant = GroqAssistant(
            api_key=os.getenv("GROQ_API_KEY"),
            model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        )
    return st.session_state.assistant


with st.sidebar:
    st.header("Supabase")
    st.caption("Read-only connection check. No trip or preference data is saved.")
    if st.button("Check Supabase connection"):
        publishable_key = os.getenv("SUPABASE_PUBLISHABLE_KEY") or os.getenv(
            "SUPABASE_ANON_KEY"
        )
        try:
            check_supabase_connection(
                os.getenv("SUPABASE_URL"),
                publishable_key,
            )
            st.success("Connected to Supabase; the preference table is readable.")
        except SupabaseTableNotConfigured as exc:
            st.info(str(exc))
        except (SupabaseNotConfigured, SupabaseConnectionError) as exc:
            st.error(str(exc))

    st.header("Privacy & memory")
    st.caption(
        "LangChain keeps summary memory only for this active session. "
        "No chat history or preference summary is saved to Supabase."
    )
    if st.button("Clear session memory"):
        st.session_state.pop("assistant", None)
        st.session_state["chat_messages"] = []
        st.success("Session memory cleared.")

with st.form("trip_search"):
    col1, col2 = st.columns(2)
    origin = col1.text_input("Origin", placeholder="Delhi")
    destination = col2.text_input("Destination", placeholder="Jaipur")
    col3, col4 = st.columns(2)
    travel_date = col3.date_input("Travel date", value=date.today())
    passengers = col4.number_input("Passengers", 1, 10, 1)
    constraints = st.text_area("Constraints", placeholder="e.g. overnight, wheelchair access")
    route_count = st.selectbox("Number of route alternatives", [2, 3, 4], index=1)
    submitted = st.form_submit_button("Plan my trip")


if submitted:
    st.session_state.pop("trip_plan", None)
    if len(origin.strip()) < 2:
        st.error("Enter an origin city or place name with at least 2 characters.")
    elif len(destination.strip()) < 2:
        st.error("Enter a destination city or place name with at least 2 characters.")
    else:
        try:
            request = TripRequest(
                origin=origin,
                destination=destination,
                travel_date=travel_date,
                passengers=int(passengers),
                constraints=constraints.strip(),
            )
            trip_plan = get_assistant().plan_trip(request, route_count=route_count)
            st.session_state["trip_plan"] = trip_plan
        except ValueError as exc:
            st.error(str(exc))
        except (RuntimeError, APIError) as exc:
            st.error(f"Could not generate route suggestions: {exc}")

trip_plan = st.session_state.get("trip_plan")
if trip_plan:
    st.subheader("Suggested bus itineraries")
    st.warning(
        "These routes and durations are generated from general model knowledge. "
        "They are estimates—not live schedules, verified services, or availability."
    )
    fastest = trip_plan.routes[0]
    st.success(
        f"Fastest estimated option: **{fastest.route_name}** "
        f"(about {fastest.estimated_duration_hours:g} hours). "
        "This is the shortest estimate among the suggestions, not a verified fastest service."
    )
    for index, route in enumerate(trip_plan.routes, start=1):
        with st.container(border=True):
            st.markdown(f"**{index}. {route.route_name}**")
            st.write(
                f"Estimated total time: about {route.estimated_duration_hours:g} hours · "
                f"Estimated transfers: {route.transfers}"
            )
            st.write("Route: " + " → ".join(route.legs))
            st.write(route.why_choose)
            if route.assumptions:
                st.caption("Assumptions / uncertainties: " + "; ".join(route.assumptions))


st.divider()
st.subheader("Assistant")
for message in st.session_state.get("chat_messages", []):
    with st.chat_message(message["role"]):
        st.write(message["content"])

with st.form("assistant_form"):
    question = st.text_input(
        "Ask a question about your trip",
        placeholder="For example: suggest a few activities at my destination",
    )
    ask_submitted = st.form_submit_button("Ask")

if ask_submitted and question.strip():
    try:
        plan = st.session_state.get("trip_plan")
        trip_context = (
            "\n".join(
                f"{route.route_name}: {' → '.join(route.legs)}, "
                f"estimated {route.estimated_duration_hours:g} hours."
                for route in plan.routes
            )
            if plan
            else None
        )
        answer = get_assistant().ask(question.strip(), trip_context=trip_context)
        st.session_state.setdefault("chat_messages", []).extend(
            [
                {"role": "user", "content": question.strip()},
                {"role": "assistant", "content": answer},
            ]
        )
        st.rerun()
    except (RuntimeError, ValueError, APIError) as exc:
        st.error(f"Conversational assistant unavailable: {exc}")
