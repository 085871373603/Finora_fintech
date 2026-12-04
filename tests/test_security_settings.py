import json
import tempfile
import unittest
from pathlib import Path

from finora.security import ConfigurationError, validate_api_base_url, validate_client_id
from finora.settings import SettingsStore


class URLValidationTests(unittest.TestCase):
    def test_https_url_normalized(self):
        self.assertEqual(validate_api_base_url("https://api.example.com/v1/"), "https://api.example.com/v1")

    def test_reject_http(self):
        with self.assertRaises(ConfigurationError):
            validate_api_base_url("http://api.example.com")

    def test_reject_userinfo(self):
        with self.assertRaises(ConfigurationError):
            validate_api_base_url("https://user:pass@api.example.com")

    def test_reject_query_and_fragment(self):
        with self.assertRaises(ConfigurationError):
            validate_api_base_url("https://api.example.com?token=secret")

    def test_reject_blank(self):
        with self.assertRaises(ConfigurationError):
            validate_api_base_url("")

    def test_client_id_length(self):
        with self.assertRaises(ConfigurationError):
            validate_client_id("x" * 121)


class SettingsTests(unittest.TestCase):
    def test_save_load_and_no_token_field(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = SettingsStore(tmp)
            saved = store.save("https://api.example.com", "finora-mobile")
            self.assertEqual(saved["api_base_url"], "https://api.example.com")
            loaded = store.load()
            self.assertEqual(loaded["client_id"], "finora-mobile")
            payload = json.loads((Path(tmp) / "connection.json").read_text())
            self.assertNotIn("token", payload)
            self.assertNotIn("password", payload)

    def test_corrupt_file_does_not_break_startup(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "connection.json"
            path.write_text("not-json")
            self.assertEqual(SettingsStore(tmp).load(), {"api_base_url": "", "client_id": ""})


if __name__ == "__main__":
    unittest.main()
