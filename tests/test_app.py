import json
import unittest
from application import application


def request(path, method="GET"):
    result = {}

    def start_response(status, headers):
        result["status"] = status
        result["headers"] = dict(headers)

    data = b"".join(application(
        {"PATH_INFO": path, "REQUEST_METHOD": method},
        start_response
    ))

    return result["status"], result["headers"], json.loads(data)


class InventoryTests(unittest.TestCase):

    def test_home(self):
        self.assertEqual(
            request("/")[2]["service"], "inventory"
        )

    def test_health(self):
        status, headers, body = request("/health")
        self.assertEqual(status, "200 OK")
        self.assertEqual(body, {"status": "ok"})

    def test_list(self):
        status, _, items = request("/items")
        self.assertEqual(status, "200 OK")
        self.assertEqual(len(items), 3)

    def test_item(self):
        self.assertEqual(
            request("/items/1")[2]["name"], "Notebook"
        )

    def test_missing(self):
        self.assertEqual(
            request("/items/999")[0], "404 Not Found"
        )

    def test_method(self):
        self.assertEqual(
            request("/items", "POST")[0],
            "405 Method Not Allowed"
        )


if __name__ == "__main__":
    unittest.main()