import unittest
from unittest.mock import patch

from utils.validators import validate_url


class ValidateUrlTests(unittest.TestCase):
    @patch("utils.validators.socket.getaddrinfo")
    def test_accepts_unknown_domains_with_public_dns(self, getaddrinfo):
        getaddrinfo.return_value = [
            (2, 1, 6, "", ("93.184.216.34", 443)),
            (10, 1, 6, "", ("2606:2800:220:1:248:1893:25c8:1946", 443, 0, 0)),
        ]

        self.assertEqual(
            validate_url("https://video-platform.example/watch?id=123"),
            (True, None),
        )
        getaddrinfo.assert_called_once()

    @patch("utils.validators.socket.getaddrinfo")
    def test_rejects_internal_ip_addresses_and_hosts(self, getaddrinfo):
        getaddrinfo.return_value = [
            (2, 1, 6, "", ("127.0.0.1", 443)),
        ]
        for url in (
            "http://localhost:5000/api/health",
            "http://127.0.0.1/admin",
            "http://169.254.169.254/latest/meta-data",
            "http://192.168.1.10/",
        ):
            with self.subTest(url=url):
                valid, error = validate_url(url)
                self.assertFalse(valid)
                self.assertTrue(error)

    @patch("utils.validators.socket.getaddrinfo")
    def test_rejects_domains_resolving_to_private_addresses(self, getaddrinfo):
        getaddrinfo.return_value = [
            (2, 1, 6, "", ("93.184.216.34", 443)),
            (2, 1, 6, "", ("10.0.0.5", 443)),
        ]

        self.assertFalse(validate_url("https://rebind.example/video")[0])

    @patch("utils.validators.socket.getaddrinfo", side_effect=OSError("DNS failed"))
    def test_rejects_domains_that_do_not_resolve(self, _getaddrinfo):
        self.assertFalse(validate_url("https://unresolved.example/video")[0])

    @patch("utils.validators.socket.getaddrinfo")
    def test_rejects_invalid_schemes_credentials_and_malformed_urls(self, getaddrinfo):
        getaddrinfo.return_value = [
            (2, 1, 6, "", ("93.184.216.34", 443)),
        ]
        for url in (
            "file:///etc/passwd",
            "javascript:alert(1)",
            "https://user:pass@youtube.com/watch?v=abc",
            "https://@youtube.com/watch?v=abc",
            "https://video-platform.example:invalid/video",
        ):
            with self.subTest(url=url):
                self.assertFalse(validate_url(url)[0])

    def test_rejects_non_string_and_oversized_values(self):
        self.assertFalse(validate_url(None)[0])
        self.assertFalse(validate_url(123)[0])
        self.assertFalse(validate_url(f"https://youtube.com/{'a' * 2049}")[0])


if __name__ == "__main__":
    unittest.main()
