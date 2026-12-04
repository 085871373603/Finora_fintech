import unittest
from unittest.mock import Mock, patch

from finora.api_client import FinoraAPIClient
from finora.security import ConfigurationError


class APIClientTests(unittest.TestCase):
    @patch("finora.api_client.requests.get")
    def test_health_uses_verified_https_and_ephemeral_bearer(self, get):
        response = Mock()
        response.ok = True
        response.status_code = 200
        get.return_value = response

        result = FinoraAPIClient().check_health(
            "https://api.example.com/v1", "finora-mobile", "shortlivedtoken"
        )

        self.assertTrue(result.ok)
        args, kwargs = get.call_args
        self.assertEqual(args[0], "https://api.example.com/v1/health")
        self.assertTrue(kwargs["verify"])
        self.assertFalse(kwargs["allow_redirects"])
        self.assertEqual(kwargs["headers"]["X-Client-ID"], "finora-mobile")
        self.assertEqual(kwargs["headers"]["Authorization"], "Bearer shortlivedtoken")
        self.assertEqual(kwargs["timeout"], (5.0, 10.0))

    @patch("finora.api_client.requests.get")
    def test_reject_http_before_network_call(self, get):
        with self.assertRaises(ConfigurationError):
            FinoraAPIClient().check_health("http://api.example.com")
        get.assert_not_called()

    @patch("finora.api_client.requests.get")
    def test_reject_redirect(self, get):
        response = Mock()
        response.ok = True
        response.status_code = 302
        get.return_value = response
        with self.assertRaises(ConnectionError):
            FinoraAPIClient().check_health("https://api.example.com")


if __name__ == "__main__":
    unittest.main()
