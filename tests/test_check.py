import unittest

from helpers import tiny_hospital, valid_lunch_plan
from trayroute.check import check_plan, summarise
from trayroute.models import Plan, Stop, Trip

LUNCH = ("lunch",)


def kinds(violations):
    return {v.kind for v in violations}


class CheckPlanTest(unittest.TestCase):
    def setUp(self):
        self.hospital = tiny_hospital()

    def test_valid_plan_has_no_violations(self):
        self.assertEqual(check_plan(self.hospital, valid_lunch_plan(), LUNCH), [])

    def test_too_many_trays_on_trolley(self):
        plan = valid_lunch_plan()
        plan.trips[0].stops.append(Stop("P3", "L3"))
        del plan.trips[1]
        self.assertIn("capacity", kinds(check_plan(self.hospital, plan, LUNCH)))

    def test_hot_meal_on_unheated_trolley(self):
        plan = valid_lunch_plan()
        plan.trips[1].stops[0] = Stop("P3", "L3")
        self.assertEqual(kinds(check_plan(self.hospital, plan, LUNCH)), {"heated"})

    def test_allergy_and_missing_diet_tag_are_both_caught(self):
        plan = valid_lunch_plan()
        plan.trips[1].stops[0] = Stop("P3", "L1")
        plan.trips[0].stops[1] = Stop("P2", "L2")
        diet = [v for v in check_plan(self.hospital, plan, LUNCH) if v.kind == "diet"]
        self.assertEqual(len(diet), 2)
        self.assertTrue(any("nuts" in v.detail for v in diet))
        self.assertTrue(any("low_sugar" in v.detail for v in diet))

    def test_served_outside_window(self):
        plan = valid_lunch_plan()
        plan.trips[1].depart = 790.0
        self.assertIn("window", kinds(check_plan(self.hospital, plan, LUNCH)))

    def test_hot_food_too_long_after_kitchen(self):
        plan = valid_lunch_plan()
        del plan.unassigned[("P4", "lunch")]
        plan.trips.append(Trip("TH", "S1", "B1", "lunch", 686.0, [Stop("P4", "L3")]))
        found = kinds(check_plan(self.hospital, plan, LUNCH))
        self.assertIn("hot_late", found)
        self.assertNotIn("window", found)

    def test_staff_off_shift(self):
        plan = valid_lunch_plan()
        plan.trips[1].staff = "S3"
        self.assertEqual(kinds(check_plan(self.hospital, plan, LUNCH)), {"shift"})

    def test_trolley_used_twice_at_once(self):
        plan = valid_lunch_plan()
        plan.trips[1].trolley = "TH"
        self.assertIn("overlap", kinds(check_plan(self.hospital, plan, LUNCH)))

    def test_missing_patient(self):
        plan = valid_lunch_plan()
        del plan.trips[1]
        violations = check_plan(self.hospital, plan, LUNCH)
        self.assertEqual(kinds(violations), {"coverage"})
        self.assertIn("P3", violations[0].detail)

    def test_patient_planned_and_unassigned(self):
        plan = valid_lunch_plan()
        plan.unassigned[("P1", "lunch")] = "Fasting."
        self.assertEqual(kinds(check_plan(self.hospital, plan, LUNCH)), {"coverage"})

    def test_unassigned_needs_a_reason(self):
        plan = valid_lunch_plan()
        plan.unassigned[("P4", "lunch")] = " "
        self.assertEqual(kinds(check_plan(self.hospital, plan, LUNCH)), {"reason"})

    def test_unknown_trolley(self):
        plan = valid_lunch_plan()
        plan.trips[0].trolley = "T999"
        self.assertIn("unknown", kinds(check_plan(self.hospital, plan, LUNCH)))

    def test_summary_counts(self):
        summary = summarise(self.hospital, valid_lunch_plan())
        self.assertEqual((summary.trips, summary.trays, summary.unassigned), (2, 3, 1))
        self.assertEqual(summary.on_time_rate, 1.0)
        self.assertGreater(summary.walking_km, 0)

    def test_empty_plan_reports_every_patient(self):
        violations = check_plan(self.hospital, Plan(), LUNCH)
        self.assertEqual(len(violations), 4)


if __name__ == "__main__":
    unittest.main()
