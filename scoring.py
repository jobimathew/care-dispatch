# ─────────────────────────────────────────────
# WEIGHTS per customer type
# (everything we designed together)
# ─────────────────────────────────────────────

WEIGHTS = {
    "new": {
        "travel":    0.45,
        "workload":  0.35,
        "preferred": 0.10,
        "priority":  0.10,
    },
    "returning": {
        "travel":    0.30,
        "workload":  0.20,
        "preferred": 0.40,
        "priority":  0.10,
    },
    "critical": {
        "travel":    0.25,
        "workload":  0.15,
        "preferred": 0.55,
        "priority":  0.05,
    },
}


def travel_score(helper_minutes: int, max_minutes: int) -> float:
    """Closer = higher score. Furthest helper always scores 0."""
    if max_minutes == 0:
        return 1.0
    return 1 - (helper_minutes / max_minutes)


def workload_score(helper: dict) -> float:
    """
    Helper with fewer hours this week scores higher.
    Score = 0 if at or over weekly target.
    """
    worked = helper["hours_worked_this_week"]
    target = helper["weekly_target"]
    if worked >= target:
        return 0.0
    return 1 - (worked / target)


def preferred_score(helper: dict, preferred_helper_id) -> float:
    """1.0 if this is the customer's preferred helper, else 0."""
    if preferred_helper_id is None:
        return 0.0
    return 1.0 if helper["id"] == preferred_helper_id else 0.0


def priority_score(helper: dict, max_years: int) -> float:
    """
    Seniority bonus — only activates if helper is below
    their minimum guaranteed hours this week.
    Senior employees protected when shifts are scarce.
    """
    below_minimum = helper["hours_worked_this_week"] < helper["minimum_guaranteed_hours"]
    if not below_minimum:
        return 0.0
    if max_years == 0:
        return 0.0
    return helper["years_with_company"] / max_years


def score_helpers(helpers: list, customer: dict, travel_times: dict) -> list:
    """
    Runs the full scoring formula for all eligible helpers.
    Returns top 3, sorted by score descending.
    """
    customer_type = customer.get("type", "new")
    preferred_id  = customer.get("preferred_helper_id")
    task_type     = customer.get("task_type", "")
    weights       = WEIGHTS[customer_type]

    # Filter: only helpers with the right skill
    eligible = helpers
    if task_type:
        eligible = [h for h in helpers if task_type in h["skills"]]

    if not eligible:
        return []

    # Pre-compute normalization denominators
    max_minutes = max(travel_times[h["id"]] for h in eligible)
    max_years   = max(h["years_with_company"] for h in eligible)

    results = []
    for helper in eligible:
        t_score  = travel_score(travel_times[helper["id"]], max_minutes)
        w_score  = workload_score(helper)
        p_score  = preferred_score(helper, preferred_id)
        pr_score = priority_score(helper, max_years)

        final = (
            t_score  * weights["travel"]  +
            w_score  * weights["workload"] +
            p_score  * weights["preferred"] +
            pr_score * weights["priority"]
        )

        results.append({
            "id":             helper["id"],
            "name":           helper["name"],
            "final_score":    round(final, 3),
            "travel_mins":    travel_times[helper["id"]],
            "travel_score":   round(t_score, 2),
            "workload_score": round(w_score, 2),
            "preferred":      p_score == 1.0,
            "priority":       round(pr_score, 2),
            "hours_done":     helper["hours_worked_this_week"],
            "hours_target":   helper["weekly_target"],
            "skills":         helper["skills"],
        })

    results.sort(key=lambda x: x["final_score"], reverse=True)
    return results[:3]
