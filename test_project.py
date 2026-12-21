import unittest
from library_api import app


class BookTests(unittest.TestCase):
    def test_lookup(self):
        client = app.test_client()
        self.assertEqual(client.get("/books/1").status_code, 200)
        response = client.get("/books/99")
        self.assertEqual(response.status_code, 404)
        self.assertIn("book_id", client.get("/books/77").get_json())
        # Add a regression check here.
        self.assertEqual(response.get_json()["book_id"], 99)
