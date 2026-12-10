"""Hospital, patient, meal, trolley, staff and plan records."""

from dataclasses import dataclass, field

MEAL_TYPES = ("breakfast", "lunch", "tea", "dinner")


@dataclass(frozen=True, slots=True)
class Ward:
    id: str
    building: str
    floor: int
    x: float
    y: float
    beds: int


@dataclass(frozen=True, slots=True)
class Building:
    id: str
    kitchen_x: float
    kitchen_y: float
    wards: tuple


@dataclass(frozen=True, slots=True)
class Patient:
    id: str
    building: str
    ward: str
    bed: int
    conditions: frozenset


@dataclass(frozen=True, slots=True)
class Meal:
    id: str
    name: str
    meal_type: str
    hot: bool
    tags: frozenset
    allergens: frozenset


@dataclass(frozen=True, slots=True)
class Trolley:
    id: str
    building: str
    kind: str
    capacity: int
    heated: bool


@dataclass(frozen=True, slots=True)
class Staff:
    id: str
    building: str
    shift_start: int
    shift_end: int


@dataclass
class Hospital:
    seed: int
    buildings: dict
    wards: dict
    patients: dict
    meals: dict
    trolleys: dict
    staff: dict

    def patients_in_ward(self, ward_id):
        found = [p for p in self.patients.values() if p.ward == ward_id]
        return sorted(found, key=lambda p: p.bed)

    def trolleys_in(self, building_id):
        found = [t for t in self.trolleys.values() if t.building == building_id]
        return sorted(found, key=lambda t: t.id)

    def staff_in(self, building_id):
        found = [s for s in self.staff.values() if s.building == building_id]
        return sorted(found, key=lambda s: s.id)

    def menu(self, meal_type):
        found = [m for m in self.meals.values() if m.meal_type == meal_type]
        return sorted(found, key=lambda m: m.id)


@dataclass(frozen=True, slots=True)
class Stop:
    patient: str
    meal: str


@dataclass
class Trip:
    trolley: str
    staff: str
    building: str
    meal_type: str
    depart: float
    stops: list


@dataclass
class Plan:
    trips: list = field(default_factory=list)
    unassigned: dict = field(default_factory=dict)
