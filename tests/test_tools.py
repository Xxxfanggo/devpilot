import unittest

from backend import tools


class TestTools(unittest.TestCase):
    def test_get_request(self):
        request = tools.get_request("req-017")
        self.assertEqual(request["request_id"], "req-017")

    def test_search_docs(self):
        doc = tools.search_docs("v2")
        self.assertEqual(doc["version"], "v2")

    def test_request_not_found(self):
        self.assertEqual(tools.get_request("req-999"), {"error": "request_not_found"})

    def test_document_not_found(self):
        self.assertEqual(tools.search_docs("v3"), {"error": "document_not_found"})

    def test_request_to_docs(self):
        request = tools.get_request("req-021")
        self.assertEqual(request["version"], "v1")
        doc = tools.search_docs(request["version"])
        self.assertEqual(doc["id"], "orders-v1")


if __name__ == "__main__":
    unittest.main(verbosity=2)
