"""Plan checker.

Walks every trip and reports every rule the plan breaks. A valid plan has
no violations.
"""

from collections import Counter
from dataclasses import dataclass

from trayroute.diet import broken_rules
from trayroute.models import MEAL_TYPES
from trayroute.rules import HOT_LIMIT_MIN, MEAL_WINDOWS, clock
from trayroute.walking import trip_timeline


@dataclass(frozen=True)
class Violation:
    kind: str
    detail: str

    def __str__(self):
        return "%-9s %s" % (self.kind, self.detail)


@dataclass
class Summary:
    trips: int
    trays: int
    unassigned: int
    walking_km: float
    on_time: int

    @property
    def on_time_rate(self):
        return self.on_time / self.trays if self.trays else 1.0


def _check_trip(hospital, trip, label, seen, busy, violations):
    trolley = hospital.trolleys.get(trip.trolley)
    staff = hospital.staff.get(trip.staff)
    if trolley is None:
        violations.append(Violation("unknown", "%s uses unknown trolley %s." % (label, trip.trolley)))
        return
    if staff is None:
        violations.append(Violation("unknown", "%s uses unknown staff %s." % (label, trip.staff)))
        return
    if trip.meal_type not in MEAL_WINDOWS:
        violations.append(Violation("unknown", "%s has unknown meal type %s." % (label, trip.meal_type)))
        return
    if trolley.building != trip.building:
        violations.append(Violation("building", "%s: trolley %s is in %s." % (label, trolley.id, trolley.building)))
    if staff.building != trip.building:
        violations.append(Violation("building", "%s: staff %s is in %s." % (label, staff.id, staff.building)))
    if len(trip.stops) > trolley.capacity:
        violations.append(Violation(
            "capacity", "%s carries %d trays, trolley %s holds %d." % (label, len(trip.stops), trolley.id, trolley.capacity)))

    known = True
    for stop in trip.stops:
        patient = hospital.patients.get(stop.patient)
        meal = hospital.meals.get(stop.meal)
        if patient is None or meal is None:
            violations.append(Violation("unknown", "%s has unknown patient or meal %s / %s." % (label, stop.patient, stop.meal)))
            known = False
            continue
        key = (patient.id, trip.meal_type)
        seen[key] += 1
        if patient.building != trip.building:
            violations.append(Violation("building", "%s: patient %s is in %s." % (label, patient.id, patient.building)))
        if meal.meal_type != trip.meal_type:
            violations.append(Violation("meal", "%s: %s is not a %s meal." % (label, meal.name, trip.meal_type)))
        for reason in broken_rules(patient, meal):
            violations.append(Violation("diet", "%s: patient %s, %s" % (label, patient.id, reason)))
        if meal.hot and not trolley.heated:
            violations.append(Violation("heated", "%s: hot %s on unheated trolley %s." % (label, meal.name, trolley.id)))
    if not known or not trip.stops:
        return

    timeline = trip_timeline(hospital, trip)
    start, end = MEAL_WINDOWS[trip.meal_type]
    for stop, (patient_id, arrival) in zip(trip.stops, timeline.arrivals):
        if arrival < start or arrival > end:
            violations.append(Violation(
                "window", "%s: patient %s served at %s, window %s-%s." % (label, patient_id, clock(arrival), clock(start), clock(end))))
        meal = hospital.meals[stop.meal]
        if meal.hot and arrival - trip.depart > HOT_LIMIT_MIN:
            violations.append(Violation(
                "hot_late", "%s: patient %s got hot food %.0f min after leaving the kitchen." % (label, patient_id, arrival - trip.depart)))
    if trip.depart < staff.shift_start or timeline.back > staff.shift_end:
        violations.append(Violation(
            "shift", "%s: staff %s works %s-%s, trip runs %s-%s." % (
                label, staff.id, clock(staff.shift_start), clock(staff.shift_end), clock(trip.depart), clock(timeline.back))))
    busy.append(("trolley", trolley.id, trip.depart, timeline.back, label))
    busy.append(("staff", staff.id, trip.depart, timeline.back, label))


def _check_overlaps(busy, violations):
    busy.sort(key=lambda item: (item[0], item[1], item[2]))
    for previous, current in zip(busy, busy[1:]):
        same = previous[0] == current[0] and previous[1] == current[1]
        if same and current[2] < previous[3]:
            violations.append(Violation(
                "overlap", "%s %s is on %s and %s at the same time." % (current[0], current[1], previous[4], current[4])))


def _check_coverage(hospital, plan, meal_types, seen, violations):
    for key, reason in plan.unassigned.items():
        if not str(reason).strip():
            violations.append(Violation("reason", "Patient %s %s is unassigned with no reason." % key))
    for patient_id in sorted(hospital.patients):
        for meal_type in meal_types:
            key = (patient_id, meal_type)
            count = seen.get(key, 0) + (1 if key in plan.unassigned else 0)
            if count == 0:
                violations.append(Violation("coverage", "Patient %s has no %s and no reason." % key))
            elif count > 1:
                violations.append(Violation("coverage", "Patient %s is planned %d times for %s." % (patient_id, count, meal_type)))


def check_plan(hospital, plan, meal_types=MEAL_TYPES):
    violations = []
    seen = Counter()
    busy = []
    for index, trip in enumerate(plan.trips):
        _check_trip(hospital, trip, "trip %d" % index, seen, busy, violations)
    _check_overlaps(busy, violations)
    _check_coverage(hospital, plan, meal_types, seen, violations)
    return violations


def summarise(hospital, plan):
    metres = 0.0
    trays = 0
    on_time = 0
    for trip in plan.trips:
        if not trip.stops:
            continue
        timeline = trip_timeline(hospital, trip)
        start, end = MEAL_WINDOWS[trip.meal_type]
        metres += timeline.metres
        trays += len(trip.stops)
        on_time += sum(1 for _, arrival in timeline.arrivals if start <= arrival <= end)
    return Summary(len(plan.trips), trays, len(plan.unassigned), metres / 1000.0, on_time)
