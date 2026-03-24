# Care Dispatch

A smart helper assignment tool built for home care coordination teams.

The idea came from a real conversation with a care coordinator in Berlin. Her team was manually checking Google Maps to calculate travel times between helpers and customers, and manually figuring out who was available and how busy everyone was. Every new customer request took several minutes of back-and-forth. This tool automates all of that.

## What it does

You enter a customer address, task type, date and time window. The system then:

- Calculates travel time from every available helper to the customer
- Checks each helper's schedule to see who is free at that time
- Scores and ranks the top 3 helpers based on four factors
- Shows a live map with green (free) and red (busy) pins so the coordinator can see the situation at a glance
- Lets the coordinator assign a helper with one click

## How the scoring works

Each helper gets a score between 0 and 1 based on four things. The weights change depending on whether the customer is new, returning, or a critical care case.

**New customer**
- Travel time: 45% (get the closest available helper)
- Workload fairness: 35% (protect helpers from being overloaded)
- Preferred helper: 10% (no history yet, so this is just a small bonus)
- Seniority protection: 10% (senior staff get priority when shifts are scarce)

**Returning customer**
- Travel time: 30%
- Workload fairness: 20%
- Preferred helper: 40% (continuity matters, send the familiar face)
- Seniority protection: 10%

**Critical customer** (high dependency, elderly, dementia)
- Travel time: 25%
- Workload fairness: 15%
- Preferred helper: 55% (relationship is the top priority)
- Seniority protection: 10%

The seniority bonus only activates if a senior helper is below their minimum guaranteed hours for the week. It stays at zero otherwise, so it never overrides a clearly better operational choice.

## Tech stack

- Python 3.9
- Streamlit for the UI
- Pydeck for the map
- Google Maps Distance Matrix API (currently mocked with random times, ready to swap in a real key)

## Running it locally

```bash
pip install streamlit pydeck
streamlit run app.py
```

## Switching to real Google Maps data

Open `maps.py` and uncomment the real function at the bottom. Add your API key from Google Cloud Console (Distance Matrix API). Nothing else needs to change.

## Project structure

```
app.py          the Streamlit UI and form logic
scoring.py      the helper ranking formula
map_view.py     the map with green and red pins
maps.py         travel time calculation (mock now, real API ready)
data.py         sample helper and customer data
```

## Background

Built as a portfolio project combining product thinking and data science. The domain is senior care in Berlin, where I work directly with elderly customers and their families. The problem is real, the conversation that sparked it was real, and the scoring logic was designed based on actual coordinator feedback about what matters: travel efficiency, workload fairness, and customer continuity.
