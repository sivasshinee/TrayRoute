import unittest

from trayroute.generate import PRESETS, generate
from trayroute.models import MEAL_TYPES


class GenerateTest(unittest.TestCase):
    def test_same_seed_same_hospital(self):
        a = generate("small", 7)
        b = generate("small", 7)
        self.assertEqual(a.patients, b.patients)
        self.assertEqual(a.meals, b.meals)

    def test_different_seed_different_patients(self):
        a = generate("small", 7)
        b = generate("small", 8)
        self.assertNotEqual(
            [p.conditions for p in a.patients.values()],
            [p.conditions for p in b.patients.values()],
        )

    def test_medium_counts(self):
        cfg = PRESETS["medium"]
        hospital = generate("medium", 1)
        self.assertEqual(len(hospital.buildings), cfg["buildings"])
        self.assertEqual(
            len(hospital.patients),
            cfg["buildings"] * cfg["wards_per_building"] * cfg["beds_per_ward"],
        )
        self.assertEqual(len(hospital.trolleys), cfg["trolleys"])
        self.assertEqual(len(hospital.staff), cfg["staff"])
        self.assertEqual(len(hospital.meals), cfg["meals_per_type"] * len(MEAL_TYPES))

    def test_full_preset_matches_the_target_scale(self):
        cfg = PRESETS["full"]
        self.assertEqual(cfg["buildings"] * cfg["wards_per_building"] * cfg["beds_per_ward"], 60000)
        self.assertEqual((cfg["trolleys"], cfg["staff"]), (1500, 2000))

    def test_everything_stays_in_its_building(self):
        hospital = generate("medium", 3)
        for patient in hospital.patients.values():
            self.assertEqual(hospital.wards[patient.ward].building, patient.building)
        for building_id in hospital.buildings:
            self.assertTrue(hospital.trolleys_in(building_id))
            self.assertTrue(any(t.heated for t in hospital.trolleys_in(building_id)))
            self.assertTrue(hospital.staff_in(building_id))

    def test_unknown_preset(self):
        with self.assertRaises(ValueError):
            generate("huge")


if __name__ == "__main__":
    unittest.main()
