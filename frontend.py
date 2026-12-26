from datetime import datetime
from pathlib import Path

import streamlit as st
from langchain_core.messages import HumanMessage

from main import app


st.set_page_config(page_title="Wayfinder | AI Travel Planner", page_icon="🌍", layout="wide")

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

    .stApp {
        background: #0b1518;
        color: #e9f1ed;
        font-family: 'DM Sans', sans-serif;
    }
    .stApp [data-testid="stHeader"] { background: transparent; }
    .block-container { max-width: 1220px; padding-top: 2rem; padding-bottom: 4rem; }
    [data-testid="stSidebar"] {
        background: #101f21;
        border-right: 1px solid #263a38;
    }
    [data-testid="stSidebar"] .block-container { padding-top: 2rem; }
    .brand {
        color: #f3f5e9;
        font-weight: 700;
        font-size: 1.15rem;
        letter-spacing: .16em;
    }
    .brand span { color: #9fd9b5; }
    .sidebar-note { color: #a5bbb2; font-size: .86rem; line-height: 1.6; }
    .sidebar-label {
        color: #8fa9a0;
        font-size: .7rem;
        font-weight: 700;
        letter-spacing: .14em;
        text-transform: uppercase;
        margin: 1.8rem 0 .7rem;
    }
    .step {
        display: flex;
        gap: .75rem;
        align-items: flex-start;
        padding: .5rem 0;
        color: #dce8df;
        font-size: .87rem;
    }
    .step-number {
        color: #9fd9b5;
        font-size: .72rem;
        font-weight: 700;
        padding-top: .13rem;
    }
    .hero {
        min-height: 300px;
        display: flex;
        align-items: flex-end;
        padding: 2.8rem;
        border: 1px solid #39554b;
        border-radius: 22px;
        overflow: hidden;
        background:
            linear-gradient(90deg, rgba(10,27,27,.96) 0%, rgba(12,31,30,.82) 48%, rgba(12,31,30,.22) 100%),
            url('https://images.unsplash.com/photo-1436491865332-7a61a109cc05?w=1600&q=80') center/cover;
    }
    .eyebrow {
        color: #b7e7c7;
        font-size: .71rem;
        font-weight: 700;
        letter-spacing: .18em;
        text-transform: uppercase;
    }
    .hero h1 {
        color: #f7f6eb;
        font-family: 'Playfair Display', Georgia, serif;
        font-size: clamp(2.5rem, 5vw, 4.2rem);
        line-height: 1.05;
        letter-spacing: -.03em;
        margin: .75rem 0;
    }
    .hero p { color: #d1e0d7; max-width: 530px; line-height: 1.6; margin: 0; }
    .section-kicker {
        color: #9fd9b5;
        font-size: .7rem;
        font-weight: 700;
        letter-spacing: .16em;
        text-transform: uppercase;
        margin-top: 1.8rem;
    }
    .section-title {
        color: #f5f5ec;
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 1.8rem;
        margin: .25rem 0 .3rem;
    }
    .section-copy { color: #b0c2ba; font-size: .93rem; line-height: 1.55; }
    div[data-testid="stForm"], div[data-testid="stVerticalBlockBorderWrapper"] > div {
        background: #132326;
        border: 1px solid #2a403b;
        border-radius: 16px;
    }
    div[data-testid="stForm"] { padding: 1.3rem; }
    .stTextInput input, .stTextArea textarea {
        background: #0e1c1e !important;
        color: #f0f5ef !important;
        border: 1px solid #38504a !important;
        border-radius: 9px !important;
    }
    .stTextInput input::placeholder, .stTextArea textarea::placeholder { color: #91a89e !important; }
    div[data-testid="stWidgetLabel"] p { color: #d9e7de; font-weight: 600; }
    div[data-testid="stButton"] > button, div[data-testid="stDownloadButton"] > button {
        border-radius: 9px;
        border: 1px solid #46655b;
        background: #1a302e;
        color: #e8f4eb;
        font-weight: 600;
    }
    div[data-testid="stButton"] > button:hover, div[data-testid="stDownloadButton"] > button:hover {
        border-color: #9fd9b5;
        color: #c1eed0;
    }
    div[data-testid="stFormSubmitButton"] > button {
        background: #b8e3c3;
        color: #10251c;
        border: 0;
        border-radius: 9px;
        font-weight: 700;
        min-height: 3rem;
    }
    div[data-testid="stFormSubmitButton"] > button:hover { background: #d0f0d7; color: #10251c; }
    [data-testid="stStatusWidget"] { background: #132326; border: 1px solid #2a403b; border-radius: 12px; }
    [data-testid="stTabs"] button { color: #b5c9bf; }
    [data-testid="stTabs"] button[aria-selected="true"] { color: #b8e3c3; }
    [data-testid="stMetric"] {
        background: #132326;
        border: 1px solid #2a403b;
        border-radius: 12px;
        padding: 1rem;
    }
    [data-testid="stMetricLabel"] { color: #b5c9bf; }
    [data-testid="stMetricValue"] { color: #f3f6eb; }
    @media (max-width: 640px) {
        .block-container { padding-top: 1rem; }
        .hero { min-height: 260px; padding: 1.5rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

AGENT_META = {
    "flight_agent": ("✈️", "Flight information", "flight_results"),
    "hotel_agent": ("🏨", "Stay research", "hotel_results"),
    "itinerary_agent": ("🗓️", "Itinerary", "itinerary"),
    "final_agent": ("✨", "Final travel plan", "final_response"),
}
EXAMPLES = {
    "Japan · 7 days": "Plan a 7-day trip to Japan with food, culture and sightseeing.",
    "Paris · 5 days": "Plan a 5-day trip to Paris with museums, cafes and local neighborhoods.",
    "Dubai · weekend": "Plan a weekend in Dubai with sightseeing and local food.",
    "Bali · 10 days": "Plan a 10-day backpacking trip to Bali on a modest budget.",
}


def choose_example(query):
    st.session_state.trip_request = query


with st.sidebar:
    st.markdown("<div class='brand'>✳ <span>WAY</span>FINDER</div>", unsafe_allow_html=True)
    st.markdown("<p class='sidebar-note'>A little help for your next big adventure.</p>", unsafe_allow_html=True)
    st.markdown("<div class='sidebar-label'>Your workspace</div>", unsafe_allow_html=True)
    thread_id = st.text_input(
        "User ID",
        value="sam",
        help="Used as the checkpoint thread ID for your travel planning session.",
    )
    st.markdown("<div class='sidebar-label'>Your planning crew</div>", unsafe_allow_html=True)
    for number, name in [
        ("01", "Flight information"),
        ("02", "Stay research"),
        ("03", "Itinerary design"),
        ("04", "Your final plan"),
    ]:
        st.markdown(
            f"<div class='step'><span class='step-number'>{number}</span><span>{name}</span></div>",
            unsafe_allow_html=True,
        )
    st.divider()
    st.caption("Powered by LangGraph, Groq, Tavily, AviationStack and PostgreSQL.")
    st.caption("Planning assistance only. No bookings are made.")

st.markdown(
    """
    <div class="hero">
        <div>
            <div class="eyebrow">Your AI travel planning companion</div>
            <h1>Go somewhere<br>wonderful.</h1>
            <p>Tell us what you have in mind. Your AI planning crew will turn
            the details into a starting point for your next adventure.</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="section-kicker">01 / The inspiration</div>
    <div class="section-title">Where to next?</div>
    <div class="section-copy">Start with an idea, or make one of these trips your own.</div>
    """,
    unsafe_allow_html=True,
)
example_columns = st.columns(len(EXAMPLES))
for column, (label, query) in zip(example_columns, EXAMPLES.items()):
    with column:
        st.button(label, on_click=choose_example, args=(query,), use_container_width=True)

st.markdown(
    """
    <div class="section-kicker">02 / Your trip brief</div>
    <div class="section-title">Make it yours.</div>
    <div class="section-copy">Share the details that matter. Everything except your trip idea is optional.</div>
    """,
    unsafe_allow_html=True,
)

with st.form("trip_form"):
    user_query = st.text_area(
        "Your trip idea",
        key="trip_request",
        placeholder="Where do you want to go? Tell us about your interests, travel style and anything else we should know.",
        height=120,
    )
    origin_column, destination_column = st.columns(2)
    with origin_column:
        origin = st.text_input("Leaving from", placeholder="e.g. Mumbai")
    with destination_column:
        destination = st.text_input("Destination", placeholder="e.g. Tokyo, Japan")
    dates_column, budget_column = st.columns(2)
    with dates_column:
        dates = st.text_input("Dates or trip length", placeholder="e.g. 7 days in October")
    with budget_column:
        budget = st.text_input("Budget", placeholder="e.g. ₹2 lakh for two")
    generate = st.form_submit_button("Create my travel plan  →", use_container_width=True)

if generate:
    if not thread_id.strip():
        st.warning("Enter a user ID in the sidebar to save your planning session.")
    elif not user_query.strip():
        st.warning("Tell us a little about your trip before creating a plan.")
    else:
        details = [
            f"{label}: {value.strip()}"
            for label, value in [
                ("Leaving from", origin),
                ("Destination", destination),
                ("Dates or trip length", dates),
                ("Budget", budget),
            ]
            if value.strip()
        ]
        trip_query = "\n".join([user_query.strip(), *details])
        config = {"configurable": {"thread_id": thread_id.strip()}}
        collected = {
            "flight_results": "",
            "hotel_results": "",
            "itinerary": "",
            "final_response": "",
        }
        completed_agents = []

        st.markdown(
            "<div class='section-kicker'>Your planning crew</div>"
            "<div class='section-title'>Putting it all together.</div>",
            unsafe_allow_html=True,
        )
        with st.status("Your agents are working on your trip...", expanded=True) as status:
            for chunk in app.stream(
                {
                    "messages": [HumanMessage(content=trip_query)],
                    "user_query": trip_query,
                    "flight_results": "",
                    "hotel_results": "",
                    "itinerary": "",
                    "llm_calls": 0,
                },
                config=config,
                stream_mode="updates",
            ):
                for node_name, state_update in chunk.items():
                    if node_name not in AGENT_META:
                        continue
                    icon, label, result_key = AGENT_META[node_name]
                    if node_name == "final_agent":
                        messages = state_update.get("messages", [])
                        text = messages[-1].content if messages else ""
                    else:
                        text = state_update.get(result_key, "")
                    collected[result_key] = text
                    completed_agents.append(node_name)
                    st.write(f"{icon}  {label} complete")
            missing_agents = set(AGENT_META) - set(completed_agents)
            if missing_agents:
                raise RuntimeError(f"Planning did not complete: {', '.join(sorted(missing_agents))}")
            if not collected["final_response"]:
                raise RuntimeError("The final agent did not return a travel plan.")
            status.update(label="Your travel plan is ready", state="complete", expanded=False)

        timestamp = datetime.now()
        filename = f"travel_plan_{timestamp:%Y%m%d_%H%M%S_%f}.md"
        save_dir = Path(__file__).parent / "travel_plans"
        save_dir.mkdir(exist_ok=True)
        file_content = f"""# Travel Plan
**Query:** {trip_query}

**Generated:** {timestamp:%Y-%m-%d %H:%M:%S}
**User ID:** {thread_id.strip()}

---

## Flight Information
{collected['flight_results'] or 'N/A'}

## Hotel Information
{collected['hotel_results'] or 'N/A'}

## Itinerary
{collected['itinerary'] or 'N/A'}

## Final Travel Plan
{collected['final_response'] or 'N/A'}
"""
        (save_dir / filename).write_text(file_content, encoding="utf-8")
        st.session_state.last_plan = {
            **collected,
            "query": trip_query,
            "thread_id": thread_id.strip(),
            "completed": len(set(completed_agents)),
            "filename": filename,
            "file_content": file_content,
        }

plan = st.session_state.get("last_plan")
if plan:
    st.markdown(
        "<div class='section-kicker'>03 / Your travel plan</div>"
        "<div class='section-title'>The adventure starts here.</div>"
        "<div class='section-copy'>Review your plan and research below, then take it with you.</div>",
        unsafe_allow_html=True,
    )
    metric_columns = st.columns(3)
    metric_columns[0].metric("Planning stages", f"{plan['completed']} / 4")
    metric_columns[1].metric("Session", plan["thread_id"])
    metric_columns[2].metric("Plan", "Ready")
    st.caption(f"Trip brief: {plan['query']}")
    st.info(
        "Flight data is not filtered by your route. Hotel results are web search "
        "results, not confirmed availability. Verify details and prices before booking."
    )
    plan_tab, flight_tab, hotel_tab, itinerary_tab = st.tabs(
        ["Your plan", "Flights", "Stays", "Itinerary"]
    )
    with plan_tab:
        st.markdown(plan["final_response"] or "_No final response returned._")
    with flight_tab:
        st.markdown(plan["flight_results"] or "_No flight information returned._")
    with hotel_tab:
        st.markdown(plan["hotel_results"] or "_No hotel information returned._")
    with itinerary_tab:
        st.markdown(plan["itinerary"] or "_No itinerary returned._")
    st.download_button(
        "Download travel plan",
        data=plan["file_content"],
        file_name=plan["filename"],
        mime="text/markdown",
    )
    st.caption(f"Also saved locally in travel_plans/{plan['filename']}")
