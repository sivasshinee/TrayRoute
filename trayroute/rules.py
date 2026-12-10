"""Meal windows, timing limits and walking constants."""

MEAL_WINDOWS = {
    "breakfast": (7 * 60, 8 * 60),
    "lunch": (12 * 60, 13 * 60),
    "tea": (15 * 60, 15 * 60 + 30),
    "dinner": (18 * 60, 19 * 60),
}

HOT_LIMIT_MIN = 30
WALK_M_PER_MIN = 60.0
FLOOR_METRES = 30.0
BED_SPACING_M = 3.0
SERVE_MIN = 1.0


def clock(minutes):
    whole = int(round(minutes))
    return "%02d:%02d" % (whole // 60, whole % 60)
