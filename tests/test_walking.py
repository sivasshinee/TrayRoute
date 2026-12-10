import unittest

from helpers import tiny_hospital
from trayroute.models import Stop, Trip
from trayroute.walking import kitchen_to_ward, trip_timeline


class WalkingTest(unittest.TestCase):
    def setUp(self):
        self.hospital = tiny_hospital()

    def test_floors_add_lift_distance(self):
        building = self.hospital.buildings["B1"]
        self.assertEqual(kitchen_to_ward(building, self.hospital.wards["W1"]), 30.0)
        self.assertEqual(kitchen_to_ward(building, self.hospital.wards["W2"]), 1900.0 + 5 * 30.0)

    def test_arrivals_follow_stop_order(self):
        trip = Trip("TC", "S1", "B1", "lunch", 720.0, [Stop("P1", "L2"), Stop("P3", "L2")])
        timeline = trip_timeline(self.hospital, trip)
        (first, t1), (second, t2) = timeline.arrivals
        self.assertEqual((first, second), ("P1", "P3"))
        self.assertAlmostEqual(t1, 720.5)
        self.assertAlmostEqual(t2, 720.5 + 1.0 + 0.1)
        self.assertAlmostEqual(timeline.metres, 30 + 6 + 6 + 30)

    def test_empty_trip(self):
        timeline = trip_timeline(self.hospital, Trip("TC", "S1", "B1", "lunch", 700.0, []))
        self.assertEqual((timeline.arrivals, timeline.back, timeline.metres), ([], 700.0, 0.0))


if __name__ == "__main__":
    unittest.main()
