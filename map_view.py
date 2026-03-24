import datetime
import pydeck as pdk
import streamlit as st


def is_helper_busy(helper: dict, visit_date: str, time_start: str, time_end: str) -> dict:
    """
    Checks if a helper has a shift overlapping the requested time window.
    Returns {"busy": True/False, "shift": "09:00-11:00" or None}
    """
    try:
        fmt_full  = "%Y-%m-%d %H:%M:%S"
        fmt_short = "%Y-%m-%d %H:%M"

        def parse_time(date_str, time_str):
            combined = f"{date_str} {time_str}"
            try:
                return datetime.datetime.strptime(combined, fmt_full)
            except ValueError:
                return datetime.datetime.strptime(combined, fmt_short)

        req_start = parse_time(visit_date, time_start)
        req_end   = parse_time(visit_date, time_end)

        for shift in helper.get("shifts", []):
            if shift["date"] != visit_date:
                continue
            s_start = datetime.datetime.strptime(f"{visit_date} {shift['start']}", fmt_short)
            s_end   = datetime.datetime.strptime(f"{visit_date} {shift['end']}",   fmt_short)

            if req_start < s_end and req_end > s_start:
                return {"busy": True, "shift": f"{shift['start']}–{shift['end']}"}

    except Exception as e:
        return {"busy": False, "shift": None}

    return {"busy": False, "shift": None}


def show_map(helpers, customer_lat, customer_lng, customer_address,
             visit_date, time_start, time_end, travel_times):
    """
    Shows a pydeck map with helper and customer pins.
    Green = free, Red = busy.
    """

    # Build data points
    points = []

    # Customer
    points.append({
        "name": "📍 Customer",
        "address": customer_address,
        "lat": customer_lat,
        "lng": customer_lng,
        "color": [55, 138, 221],
        "size": 200,
        "info": customer_address,
        "label": "📍 Customer",
        "text_color": [55, 138, 221, 255],
    })

    # Helpers
    for helper in helpers:
        status = is_helper_busy(helper, visit_date, time_start, time_end)
        travel = travel_times.get(helper["id"], "?")

        if status["busy"]:
            color = [226, 75, 74]   # red
            info  = f"Busy: {status['shift']} · {travel} min away"
        else:
            color = [29, 158, 117]  # green
            info  = f"Free ✓ · {travel} min away"

        points.append({
            "name": helper["name"],
            "address": helper["location"],
            "lat": helper["lat"],
            "lng": helper["lng"],
            "color": color,
            "size": 150,
            "info": info,
            "label": f"{helper['name']} · {'Busy ' + status['shift'] if status['busy'] else 'Free ✓'}",
            "text_color": [226, 75, 74, 255] if status["busy"] else [29, 158, 117, 255],
        })

    # Lines from each helper to customer
    lines = []
    for helper in helpers:
        status = is_helper_busy(helper, visit_date, time_start, time_end)
        lines.append({
            "from_lat": helper["lat"],
            "from_lng": helper["lng"],
            "to_lat":   customer_lat,
            "to_lng":   customer_lng,
            "color": [226, 75, 74, 120] if status["busy"] else [29, 158, 117, 120],
        })

    scatter_layer = pdk.Layer(
        "ScatterplotLayer",
        data=points,
        get_position=["lng", "lat"],
        get_fill_color="color",
        get_radius="size",
        pickable=True,
        opacity=0.9,
    )

    text_layer = pdk.Layer(
        "TextLayer",
        data=points,
        get_position=["lng", "lat"],
        get_text="label",
        get_color="text_color",
        get_size=14,
        get_alignment_baseline="'bottom'",
        get_anchor="'middle'",
        get_pixel_offset=[0, -18],
        background=True,
        get_background_color=[255, 255, 255, 200],
        get_border_color=[200, 200, 200, 255],
        get_border_width=1,
    )

    line_layer = pdk.Layer(
        "LineLayer",
        data=lines,
        get_source_position=["from_lng", "from_lat"],
        get_target_position=["to_lng", "to_lat"],
        get_color="color",
        get_width=2,
        pickable=False,
    )

    view = pdk.ViewState(
        latitude=customer_lat,
        longitude=customer_lng,
        zoom=11,
        pitch=0,
    )

    deck = pdk.Deck(
        layers=[line_layer, scatter_layer, text_layer],
        initial_view_state=view,
        tooltip={"text": "{name}\n{info}"},
        map_style="mapbox://styles/mapbox/light-v9",
    )

    st.pydeck_chart(deck)
