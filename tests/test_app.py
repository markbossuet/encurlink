import os
import tempfile
import unittest

from app import app


class EncurlinkTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        app.config.update(TESTING=True, DATABASE=os.path.join(self.tmp.name, "test.db"))
        self.client = app.test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def create(self, **data):
        return self.client.post("/api/links", json=data)

    def test_home(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_create_redirect_and_count(self):
        response = self.create(url="exemplo.com/pagina")
        self.assertEqual(response.status_code, 201)
        code = response.json["code"]
        self.assertEqual(len(code), 6)

        redirect = self.client.get("/" + code)
        self.assertEqual(redirect.status_code, 302)
        self.assertEqual(redirect.location, "https://exemplo.com/pagina")
        self.assertEqual(self.client.get("/api/links").json[0]["clicks"], 1)

    def test_duplicate_alias(self):
        self.assertEqual(self.create(url="exemplo.com", alias="meu-link").status_code, 201)
        self.assertEqual(self.create(url="exemplo.com", alias="meu-link").status_code, 409)

    def test_invalid_input(self):
        for url in ["", "javascript:alert(1)", "ftp://exemplo.com", "abc", "http://[x"]:
            with self.subTest(url=url):
                self.assertEqual(self.create(url=url).status_code, 400)
        self.assertEqual(self.create(url="exemplo.com", alias="api").status_code, 400)

    def test_unknown_code(self):
        self.assertEqual(self.client.get("/naoexiste").status_code, 404)


if __name__ == "__main__":
    unittest.main()
