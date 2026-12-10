import unittest

from trayroute.diet import allowed_meals, broken_rules, meal_allowed
from trayroute.models import Meal, Patient


def patient(*conditions):
    return Patient("P1", "B1", "W1", 0, frozenset(conditions))


def meal(meal_id, tags=(), allergens=()):
    return Meal(meal_id, meal_id, "lunch", False, frozenset(tags), frozenset(allergens))


class DietTest(unittest.TestCase):
    def test_no_conditions_allows_any_meal(self):
        self.assertTrue(meal_allowed(patient(), meal("M", allergens=("nuts", "dairy"))))

    def test_kidney_needs_both_tags(self):
        self.assertFalse(meal_allowed(patient("kidney"), meal("M", tags=("low_salt",))))
        self.assertTrue(meal_allowed(patient("kidney"), meal("M", tags=("low_salt", "low_potassium"))))

    def test_allergy_blocks_meal(self):
        reasons = broken_rules(patient("nut_allergy"), meal("M", allergens=("nuts",)))
        self.assertEqual(len(reasons), 1)
        self.assertIn("nuts", reasons[0])

    def test_several_conditions_must_all_be_met(self):
        p = patient("diabetes", "kidney", "nut_allergy")
        almost = meal("A", tags=("low_sugar", "low_salt", "low_potassium"), allergens=("nuts",))
        right = meal("B", tags=("low_sugar", "low_salt", "low_potassium"))
        self.assertEqual(len(broken_rules(p, almost)), 1)
        self.assertEqual(allowed_meals(p, [almost, right]), [right])

    def test_every_broken_rule_is_listed(self):
        p = patient("diabetes", "heart", "dairy_allergy")
        reasons = broken_rules(p, meal("M", allergens=("dairy",)))
        self.assertEqual(len(reasons), 4)

    def test_unknown_condition_is_reported(self):
        self.assertIn("Unknown condition", broken_rules(patient("flu"), meal("M"))[0])


if __name__ == "__main__":
    unittest.main()
