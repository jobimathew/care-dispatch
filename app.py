import streamlit as st
import datetime
from data import helpers, customers
from maps import get_travel_times
from scoring import score_helpers
from map_view import show_map, is_helper_busy

st.set_page_config(
    page_title="Care Dispatch",
    page_icon="🏠",
    layout="centered",
)

st.title("🏠 Care Dispatch")
st.caption("Enter a new customer request — the system suggests the best helper automatically.")

st.divider()

# ─────────────────────────────────────────────
# INPUT FORM
# ─────────────────────────────────────────────

with st.form("new_request"):
    st.subheader("New customer request")

    col1, col2 = st.columns(2)

    with col1:
        address = st.text_input(
            "Customer address",
            placeholder="e.g. Torstraße 1, Mitte, Berlin"
        )
        task_type = st.selectbox(
            "Task type",
            ["housework", "yard work", "window cleaning"]
        )
        visit_date = st.date_input(
            "Visit date",
            value=datetime.date.today(),
            min_value=datetime.date.today()
        )

    with col2:
        customer_type = st.selectbox(
            "Customer type",
            ["new", "returning", "critical"],
            help="New = first visit. Returning = knows a helper. Critical = high dependency."
        )
        preferred_helper_name = st.selectbox(
            "Preferred helper (optional)",
            ["None"] + [h["name"] for h in helpers]
        )
        col_start, col_end = st.columns(2)
        with col_start:
            time_start = st.time_input("From", value=datetime.time(9, 0))
        with col_end:
            time_end = st.time_input("To", value=datetime.time(11, 0))

    submitted = st.form_submit_button("Find best helpers →", use_container_width=True)


# ─────────────────────────────────────────────
# RESULTS
# ─────────────────────────────────────────────

if submitted:
    if not address:
        st.warning("Please enter a customer address.")
        st.stop()

    if time_end <= time_start:
        st.warning("End time must be after start time.")
        st.stop()

    duration_mins = int(
        (datetime.datetime.combine(datetime.date.today(), time_end) -
         datetime.datetime.combine(datetime.date.today(), time_start)).seconds / 60
    )

    preferred_id = None
    if preferred_helper_name != "None":
        match = [h for h in helpers if h["name"] == preferred_helper_name]
        if match:
            preferred_id = match[0]["id"]

    customer = {
        "type":                customer_type,
        "task_type":           task_type,
        "preferred_helper_id": preferred_id,
        "address":             address,
        "visit_date":          str(visit_date),
        "time_start":          str(time_start),
        "time_end":            str(time_end),
        "duration_mins":       duration_mins,
    }

    with st.spinner("Calculating travel times and scores..."):
        travel_times = get_travel_times(address, helpers)
        top3 = score_helpers(helpers, customer, travel_times)

    if not top3:
        st.error("No helpers available with the right skills. Check helper profiles.")
        st.stop()

    st.divider()
    st.subheader(f"Top 3 helpers — {customer_type} customer · {task_type}")
    st.caption(f"📅 {visit_date.strftime('%A, %d %B %Y')}  ·  🕐 {time_start.strftime('%H:%M')} – {time_end.strftime('%H:%M')}  ·  {duration_mins} mins")

    for i, r in enumerate(top3):
        rank_label = ["🥇", "🥈", "🥉"][i]
        h_data     = next(h for h in helpers if h["id"] == r["id"])
        status     = is_helper_busy(h_data, str(visit_date), str(time_start), str(time_end))

        with st.container(border=True):
            col1, col2, col3 = st.columns([2, 3, 1])

            with col1:
                st.markdown(f"### {rank_label} {r['name']}")
                st.caption(f"{r['travel_mins']} min away")
                if status["busy"]:
                    st.error(f"🔴 Busy {status['shift']} — suggest after {status['shift'].split('–')[1]}")
                else:
                    st.success("🟢 Free at this time")
                if r["preferred"]:
                    st.info("⭐ Customer's preferred helper")
                if r["priority"] > 0:
                    st.info(f"🔒 Seniority bonus {r['priority']:.2f}")

            with col2:
                st.caption("Score breakdown")
                labels = ["Travel", "Workload", "Preferred", "Priority"]
                values = [
                    r["travel_score"],
                    r["workload_score"],
                    1.0 if r["preferred"] else 0.0,
                    r["priority"],
                ]
                for label, val in zip(labels, values):
                    st.progress(val, text=f"{label}: {val:.2f}")
                st.caption(f"Hours this week: {r['hours_done']} / {r['hours_target']}")

            with col3:
                st.metric("Final score", r["final_score"])
                if not status["busy"]:
                    if st.button("Assign", key=f"assign_{r['id']}", use_container_width=True):
                        st.success(f"✅ {r['name']} assigned!")
                        st.balloons()
                else:
                    st.button("Busy", key=f"busy_{r['id']}", disabled=True, use_container_width=True)

    # ── MAP VIEW ──────────────────────────────────
    st.divider()
    st.subheader("🗺 Map view")
    st.caption("Green = free at requested time · Red = busy (shift shown above icon) · Click any pin for details")

    # Use Berlin center as mock customer location
    # Replace with real geocoding when API key is available
    customer_lat = 52.5200
    customer_lng = 13.4050

    show_map(
        helpers=helpers,
        customer_lat=customer_lat,
        customer_lng=customer_lng,
        customer_address=address,
        visit_date=str(visit_date),
        time_start=str(time_start),
        time_end=str(time_end),
        travel_times=travel_times,
    )

    st.divider()
    with st.expander("See full calculation data"):
        st.json(top3)
        st.caption("Travel times fetched (mock)")
        st.json(travel_times)
