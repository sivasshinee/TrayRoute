"""Walking distance and arrival times for a trolley trip.

Each ward has its entrance at bed 0. Beds are in a line from the entrance.
Floors add a fixed distance for the lift.
"""

from dataclasses import dataclass

from trayroute.rules import BED_SPACING_M, FLOOR_METRES, SERVE_MIN, WALK_M_PER_MIN


@dataclass
class Timeline:
    arrivals: list
    back: float
    metres: float


def kitchen_to_ward(building, ward):
    return (
        abs(ward.x - building.kitchen_x)
        + abs(ward.y - building.kitchen_y)
        + ward.floor * FLOOR_METRES
    )


def ward_to_ward(a, b):
    if a.id == b.id:
        return 0.0
    return abs(a.x - b.x) + abs(a.y - b.y) + abs(a.floor - b.floor) * FLOOR_METRES


def leg_metres(hospital, from_patient, to_patient):
    if from_patient.ward == to_patient.ward:
        return abs(from_patient.bed - to_patient.bed) * BED_SPACING_M
    a = hospital.wards[from_patient.ward]
    b = hospital.wards[to_patient.ward]
    return (
        from_patient.bed * BED_SPACING_M
        + ward_to_ward(a, b)
        + to_patient.bed * BED_SPACING_M
    )


def trip_timeline(hospital, trip):
    building = hospital.buildings[trip.building]
    now = float(trip.depart)
    metres = 0.0
    arrivals = []
    previous = None
    for stop in trip.stops:
        patient = hospital.patients[stop.patient]
        if previous is None:
            ward = hospital.wards[patient.ward]
            step = kitchen_to_ward(building, ward) + patient.bed * BED_SPACING_M
        else:
            step = leg_metres(hospital, previous, patient)
        metres += step
        now += step / WALK_M_PER_MIN
        arrivals.append((stop.patient, now))
        now += SERVE_MIN
        previous = patient
    if previous is not None:
        ward = hospital.wards[previous.ward]
        step = previous.bed * BED_SPACING_M + kitchen_to_ward(building, ward)
        metres += step
        now += step / WALK_M_PER_MIN
    return Timeline(arrivals, now, metres)
