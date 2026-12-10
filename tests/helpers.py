"""A tiny hand-made hospital where the right answers are known."""

from trayroute.models import Building, Hospital, Meal, Patient, Plan, Staff, Stop, Trip, Trolley, Ward


def tiny_hospital():
    wards = {
        "W1": Ward("W1", "B1", 0, 30.0, 0.0, 3),
        "W2": Ward("W2", "B1", 5, 1900.0, 0.0, 1),
    }
    buildings = {"B1": Building("B1", 0.0, 0.0, ("W1", "W2"))}
    patients = {
        "P1": Patient("P1", "B1", "W1", 0, frozenset()),
        "P2": Patient("P2", "B1", "W1", 1, frozenset({"diabetes"})),
        "P3": Patient("P3", "B1", "W1", 2, frozenset({"nut_allergy"})),
        "P4": Patient("P4", "B1", "W2", 0, frozenset()),
    }
    meals = {
        "L1": Meal("L1", "Satay rice", "lunch", True, frozenset({"low_sugar"}), frozenset({"nuts"})),
        "L2": Meal("L2", "Sandwich", "lunch", False, frozenset(), frozenset()),
        "L3": Meal("L3", "Fish soup", "lunch", True, frozenset({"low_sugar"}), frozenset()),
    }
    trolleys = {
        "TH": Trolley("TH", "B1", "heated", 2, True),
        "TC": Trolley("TC", "B1", "small", 3, False),
    }
    staff = {
        "S1": Staff("S1", "B1", 360, 870),
        "S2": Staff("S2", "B1", 360, 870),
        "S3": Staff("S3", "B1", 840, 1320),
    }
    return Hospital(1, buildings, wards, patients, meals, trolleys, staff)


def valid_lunch_plan():
    return Plan(
        trips=[
            Trip("TH", "S1", "B1", "lunch", 720.0, [Stop("P1", "L3"), Stop("P2", "L3")]),
            Trip("TC", "S2", "B1", "lunch", 720.0, [Stop("P3", "L2")]),
        ],
        unassigned={("P4", "lunch"): "Ward closed for cleaning."},
    )
