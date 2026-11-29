import unittest

from app.version import APP, payload


class VersionPayloadTests(unittest.TestCase):
    def test_app_name(self) -> None:
        self.assertEqual(payload("abc")["app"], APP)

    def test_version_is_passed_through(self) -> None:
        self.assertEqual(payload("abc123")["version"], "abc123")

    def test_commit_is_passed_through(self) -> None:
        self.assertEqual(payload("abc123")["commit"], "abc123")


if __name__ == "__main__":
    unittest.main()
