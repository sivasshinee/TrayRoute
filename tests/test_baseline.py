import unittest

from trayroute.baseline import plan_baseline
from trayroute.check import check_plan
from trayroute.diet import allowed_meals
from trayroute.generate import generate


class BaselineTest(unittest.TestCase):
    def test_small_hospital_has_no_rule_breaks(self):
        hospital = generate("small", 42)
        self.assertEqual(check_plan(hospital, plan_baseline(hospital)), [])

    def test_medium_hospital_breaks_only_timing_rules(self):
        hospital = generate("medium", 42)
        found = {v.kind for v in check_plan(hospital, plan_baseline(hospital))}
        self.assertTrue(found)
        self.assertLessEqual(found, {"window", "hot_late", "shift"})

    def test_unassigned_only_when_no_meal_fits(self):
        hospital = generate("medium", 42)
        plan = plan_baseline(hospital)
        for (patient_id, meal_type), reason in plan.unassigned.items():
            self.assertTrue(reason)
            patient = hospital.patients[patient_id]
            self.assertEqual(allowed_meals(patient, hospital.menu(meal_type)), [])

    def test_same_seed_same_plan(self):
        a = plan_baseline(generate("small", 5))
        b = plan_baseline(generate("small", 5))
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
