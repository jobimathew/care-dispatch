import random

# ─────────────────────────────────────────────
# MOCK version — no API key needed
# Returns fake travel times so scoring logic works today
# ─────────────────────────────────────────────

def get_travel_times(customer_address: str, helpers: list) -> dict:
    """
    Returns travel time in minutes for each helper to the customer address.

    MOCK: returns random times between 5 and 40 minutes.
    Seeded on address so the same address always gives the same result.

    TO SWITCH TO REAL GOOGLE MAPS:
    1. Get API key from console.cloud.google.com
    2. Enable 'Distance Matrix API'
    3. pip install googlemaps
    4. Replace this function with the real version below
    """
    random.seed(hash(customer_address) % 10000)
    travel_times = {}
    for helper in helpers:
        travel_times[helper["id"]] = random.randint(5, 40)
    return travel_times


# ─────────────────────────────────────────────
# REAL version — uncomment when you have an API key
# pip install googlemaps
# ─────────────────────────────────────────────

# import googlemaps
#
# def get_travel_times(customer_address: str, helpers: list) -> dict:
#     gmaps = googlemaps.Client(key="YOUR_API_KEY_HERE")
#
#     origins = [h["location"] for h in helpers]
#     destinations = [customer_address]
#
#     result = gmaps.distance_matrix(origins, destinations, mode="driving")
#
#     travel_times = {}
#     for i, helper in enumerate(helpers):
#         row = result["rows"][i]["elements"][0]
#         if row["status"] == "OK":
#             minutes = row["duration"]["value"] // 60   # seconds to minutes
#         else:
#             minutes = 9999   # unreachable
#         travel_times[helper["id"]] = minutes
#
#     return travel_times
