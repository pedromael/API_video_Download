import unittest

from utils.validators import validate_url


class ValidateUrlTests(unittest.TestCase):
    def test_accepts_supported_platform_hosts_and_subdomains(self):
        for url in (
            "https://youtube.com/watch?v=abc",
            "https://www.youtube.com/watch?v=abc",
            "https://m.youtube.com/watch?v=abc",
            "https://youtu.be/abc",
            "https://fb.watch/abc",
            "https://www.tiktok.com/@creator/video/123",
        ):
            with self.subTest(url=url):
                self.assertEqual(validate_url(url), (True, None))

    def test_rejects_internal_and_untrusted_hosts(self):
        for url in (
            "http://localhost:5000/api/health",
            "http://127.0.0.1/admin",
            "http://169.254.169.254/latest/meta-data",
            "http://192.168.1.10/",
            "https://youtube.com.attacker.example/watch?v=abc",
            "https://example.com/video",
        ):
            with self.subTest(url=url):
                valid, error = validate_url(url)
                self.assertFalse(valid)
                self.assertTrue(error)

    def test_rejects_invalid_schemes_credentials_and_ports(self):
        for url in (
            "file:///etc/passwd",
            "javascript:alert(1)",
            "https://user:pass@youtube.com/watch?v=abc",
            "https://@youtube.com/watch?v=abc",
            "https://youtube.com:8080/watch?v=abc",
            "https://youtube.com:invalid/watch?v=abc",
        ):
            with self.subTest(url=url):
                self.assertFalse(validate_url(url)[0])

    def test_rejects_non_string_and_oversized_values(self):
        self.assertFalse(validate_url(None)[0])
        self.assertFalse(validate_url(123)[0])
        self.assertFalse(validate_url(f"https://youtube.com/{'a' * 2049}")[0])


if __name__ == "__main__":
    unittest.main()
