import json
import unittest

from recommendation_service.recommendation_service import app


class RecommendationTests(unittest.TestCase):
    def setUp(self):
        """ This method is called before each test """
        app.testing = True
        self.client = app.test_client()

    def test_recommend_simple(self):
        request_data = {
            "available_cars": [
                {"id": 3, "model": "BMW 3 Series"},
                {"id": 4, "model": "Audi A4"},
            ]
        }

        response = self.client.post(
            "api/recommend",
            data=json.dumps(request_data), # convert dict to json
            content_type="application/json" # request header
        )

        # assert response status
        self.assertEqual(response.status_code, 200, "Expected status code 200")

        # parse json response body
        response_data = json.loads(response.data)

        # asser recommended_car_id is in response
        self.assertIn("recommended_car_id", response_data)

        # asser id matches first car
        expected_id = request_data["available_cars"][0]["id"]
        received_id = response_data["recommended_car_id"]
        self.assertEqual(received_id, expected_id, "ids do not match")

if __name__ == "__main__":
    unittest.main()

