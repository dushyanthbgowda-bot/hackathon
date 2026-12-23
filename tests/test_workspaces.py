import unittest
from datetime import date, timedelta
from modules import food_donation_management as food
from modules import distribution_analytics as distribution

class FoodConnectWorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.data = {
            "users": [], "donors": [{"donor_id":"D01","name":"Donor One"}], "ngos": [],
            "donations": [{
                "donation_id":"F01","donor_id":"D01","donor_name":"Donor One",
                "food_name":"Rice","food_type":"Grains","quantity":10,"original_quantity":10,
                "unit":"kg","expiry_date":(date.today()+timedelta(days=5)).isoformat()
            }],
            "requests": [{
                "request_id":"R01","ngo_id":"N01","ngo_name":"Community NGO",
                "food_name":"Rice","quantity_requested":6,"quantity_fulfilled":0,
                "unit":"kg","status":"Approved"
            }],
            "distributions":[]
        }

    def test_expired_donation_is_not_available(self):
        donation = dict(self.data["donations"][0], expiry_date=(date.today()-timedelta(days=1)).isoformat())
        self.assertFalse(food.is_available(donation))

    def test_allocation_reduces_stock_and_fulfils_request(self):
        ok, _ = distribution.allocate(self.data, {"request_id":"R01","donation_id":"F01","quantity":"4"})
        self.assertTrue(ok)
        self.assertEqual(self.data["donations"][0]["quantity"], 6)
        self.assertEqual(self.data["requests"][0]["quantity_fulfilled"], 4)
        self.assertEqual(self.data["requests"][0]["status"], "Partially fulfilled")
        self.assertEqual(len(self.data["distributions"]), 1)

    def test_allocation_cannot_exceed_available_stock_or_request(self):
        ok, _ = distribution.allocate(self.data, {"request_id":"R01","donation_id":"F01","quantity":"11"})
        self.assertFalse(ok)
        self.assertEqual(self.data["donations"][0]["quantity"], 10)
        self.assertEqual(self.data["requests"][0]["quantity_fulfilled"], 0)

    def test_food_and_unit_must_match(self):
        ok, _ = distribution.allocate(self.data, {"request_id":"R01","donation_id":"F01","quantity":"1"})
        self.assertTrue(ok)
        self.data["requests"][0]["food_name"] = "Wheat"
        ok, _ = distribution.allocate(self.data, {"request_id":"R01","donation_id":"F01","quantity":"1"})
        self.assertFalse(ok)

if __name__ == "__main__":
    unittest.main()
