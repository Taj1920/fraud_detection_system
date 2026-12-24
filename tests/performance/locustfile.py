
from locust import HttpUser, task, between,constant


class FraudDetectionUser(HttpUser):

    # wait_time = between(1, 3)
    wait_time = constant(0)

    @task
    def predict_transaction(self):

        payload = {
            "trans_date_trans_time": "2020-06-21 12:30:45",
            "cc_num": 4539861275632145,
            "merchant": "fraud_Rodriguez Group",
            "category": "grocery_pos",
            "amt": 125.75,
            "first": "John",
            "last": "Smith",
            "gender": "M",
            "street": "123 Main St",
            "city": "New York",
            "state": "NY",
            "zip": 10001,
            "lat": 40.7506,
            "long": -73.9972,
            "city_pop": 8419000,
            "job": "Software engineer",
            "dob": "1988-05-14",
            "trans_num": "a1b2c3d4e5f678901234567890abcdef",
            "unix_time": 1592742645,
            "merch_lat": 40.7128,
            "merch_long": -74.0060
        }

        with self.client.post(
            "/predict",
            json=payload,
            name="/predict",
            catch_response=True
        ) as response:

            if response.status_code == 200:
                response.success()
            else:
                response.failure(
                    f"Unexpected status: {response.status_code}"
                )
