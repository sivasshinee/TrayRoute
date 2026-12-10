"""Generate a hospital network from a seed.

The same preset and seed always give the same hospital. Nothing here is
real data: buildings, wards, patients, menus, trolleys and staff are made up.
"""

import random

from trayroute.diet import ALLERGENS, CONDITIONS, MEAL_TAGS
from trayroute.models import MEAL_TYPES, Building, Hospital, Meal, Patient, Staff, Trolley, Ward

PRESETS = {
    "small": {
        "buildings": 2,
        "wards_per_building": 4,
        "beds_per_ward": 8,
        "trolleys": 8,
        "staff": 10,
        "meals_per_type": 8,
    },
    "medium": {
        "buildings": 6,
        "wards_per_building": 20,
        "beds_per_ward": 20,
        "trolleys": 60,
        "staff": 80,
        "meals_per_type": 12,
    },
    "full": {
        "buildings": 40,
        "wards_per_building": 50,
        "beds_per_ward": 30,
        "trolleys": 1500,
        "staff": 2000,
        "meals_per_type": 16,
    },
}

CONDITION_CHANCE = {
    "diabetes": 0.20,
    "kidney": 0.08,
    "heart": 0.15,
    "coeliac": 0.03,
    "soft_diet": 0.10,
    "nut_allergy": 0.04,
    "dairy_allergy": 0.06,
}

HOT_CHANCE = {"breakfast": 0.3, "lunch": 0.6, "tea": 0.0, "dinner": 0.6}
TAG_CHANCE = 0.5
ALLERGEN_CHANCE = {"nuts": 0.2, "dairy": 0.35}

TROLLEY_KINDS = {
    "small": (20, False),
    "large": (40, False),
    "heated": (30, True),
}
TROLLEY_PATTERN = ("heated", "heated", "large", "small")

SHIFTS = {
    "early": (6 * 60, 14 * 60 + 30),
    "late": (11 * 60, 19 * 60 + 30),
}

WARDS_PER_FLOOR = 10
WARD_GRID_M = 40.0


def _share(total, parts, index):
    return total // parts + (1 if index < total % parts else 0)


def _ward_position(index):
    floor = index // WARDS_PER_FLOOR
    spot = index % WARDS_PER_FLOOR
    x = WARD_GRID_M / 2 + (spot % 5) * WARD_GRID_M
    y = WARD_GRID_M / 2 + (spot // 5) * WARD_GRID_M
    return floor, x, y


def _menu(rng, meals_per_type):
    meals = {}
    for meal_type in MEAL_TYPES:
        for number in range(1, meals_per_type + 1):
            meal_id = "%s-%02d" % (meal_type, number)
            tags = frozenset(tag for tag in MEAL_TAGS if rng.random() < TAG_CHANCE)
            allergens = frozenset(a for a in ALLERGENS if rng.random() < ALLERGEN_CHANCE[a])
            meals[meal_id] = Meal(
                id=meal_id,
                name="%s %d" % (meal_type.title(), number),
                meal_type=meal_type,
                hot=rng.random() < HOT_CHANCE[meal_type],
                tags=tags,
                allergens=allergens,
            )
    return meals


def _conditions(rng):
    return frozenset(c for c in CONDITIONS if rng.random() < CONDITION_CHANCE[c])


def generate(preset="small", seed=42):
    if preset not in PRESETS:
        raise ValueError("Unknown preset %s. Use one of: %s." % (preset, ", ".join(PRESETS)))
    cfg = PRESETS[preset]
    rng = random.Random(seed)

    buildings = {}
    wards = {}
    patients = {}
    trolleys = {}
    staff = {}
    patient_number = 0
    trolley_number = 0
    staff_number = 0
    shift_names = sorted(SHIFTS)

    for b in range(cfg["buildings"]):
        building_id = "B%02d" % (b + 1)
        ward_ids = []
        for w in range(cfg["wards_per_building"]):
            ward_id = "%s-W%02d" % (building_id, w + 1)
            floor, x, y = _ward_position(w)
            wards[ward_id] = Ward(ward_id, building_id, floor, x, y, cfg["beds_per_ward"])
            ward_ids.append(ward_id)
            for bed in range(cfg["beds_per_ward"]):
                patient_number += 1
                patient_id = "P%06d" % patient_number
                patients[patient_id] = Patient(patient_id, building_id, ward_id, bed, _conditions(rng))
        buildings[building_id] = Building(building_id, 0.0, 0.0, tuple(ward_ids))

        for t in range(_share(cfg["trolleys"], cfg["buildings"], b)):
            trolley_number += 1
            kind = TROLLEY_PATTERN[t % len(TROLLEY_PATTERN)]
            capacity, heated = TROLLEY_KINDS[kind]
            trolley_id = "T%04d" % trolley_number
            trolleys[trolley_id] = Trolley(trolley_id, building_id, kind, capacity, heated)

        for s in range(_share(cfg["staff"], cfg["buildings"], b)):
            staff_number += 1
            start, end = SHIFTS[shift_names[s % len(shift_names)]]
            staff_id = "S%04d" % staff_number
            staff[staff_id] = Staff(staff_id, building_id, start, end)

    meals = _menu(rng, cfg["meals_per_type"])
    return Hospital(seed, buildings, wards, patients, meals, trolleys, staff)
