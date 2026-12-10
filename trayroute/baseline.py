"""Benchmark planner: one trolley per ward, fixed bed order.

Every trip leaves at the start of the meal window and serves one ward in bed
order. Each patient gets the first meal on the menu that fits their diet.
It does not try to be on time or keep hot food hot; the checker shows what
that costs.
"""

from trayroute.diet import allowed_meals
from trayroute.models import MEAL_TYPES, Plan, Stop, Trip
from trayroute.rules import MEAL_WINDOWS
from trayroute.walking import trip_timeline

NO_MEAL = "No meal on the menu fits all conditions."
NO_HEATED = "No heated trolley in this building."
NO_STAFF = "No staff on shift for this meal."


def _earliest(free):
    return min(free, key=lambda item_id: (free[item_id], item_id))


def _plan_building(hospital, building, meal_type, plan):
    start, end = MEAL_WINDOWS[meal_type]
    menu = hospital.menu(meal_type)
    trolleys = hospital.trolleys_in(building.id)
    trolley_free = {t.id: float(start) for t in trolleys}
    staff_free = {
        s.id: float(start)
        for s in hospital.staff_in(building.id)
        if s.shift_start <= start and s.shift_end >= end
    }

    for ward_id in building.wards:
        stops = []
        for patient in hospital.patients_in_ward(ward_id):
            meals = allowed_meals(patient, menu)
            if meals:
                stops.append(Stop(patient.id, meals[0].id))
            else:
                plan.unassigned[(patient.id, meal_type)] = NO_MEAL
        if not stops:
            continue

        needs_heat = any(hospital.meals[s.meal].hot for s in stops)
        usable = {t.id: trolley_free[t.id] for t in trolleys if t.heated or not needs_heat}
        reason = None
        if not usable:
            reason = NO_HEATED
        elif not staff_free:
            reason = NO_STAFF
        if reason:
            for stop in stops:
                plan.unassigned[(stop.patient, meal_type)] = reason
            continue

        while stops:
            trolley_id = _earliest(usable)
            staff_id = _earliest(staff_free)
            capacity = hospital.trolleys[trolley_id].capacity
            chunk, stops = stops[:capacity], stops[capacity:]
            depart = max(usable[trolley_id], staff_free[staff_id])
            trip = Trip(trolley_id, staff_id, building.id, meal_type, depart, chunk)
            back = trip_timeline(hospital, trip).back
            usable[trolley_id] = trolley_free[trolley_id] = back
            staff_free[staff_id] = back
            plan.trips.append(trip)


def plan_baseline(hospital, meal_types=MEAL_TYPES):
    plan = Plan()
    for meal_type in meal_types:
        for building_id in sorted(hospital.buildings):
            _plan_building(hospital, hospital.buildings[building_id], meal_type, plan)
    return plan
