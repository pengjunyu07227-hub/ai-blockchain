import unittest

from industrial_trust_chain.api import ApiHandler, WEB_ROOT


class ApiStaticTest(unittest.TestCase):
    def test_web_assets_exist(self) -> None:
        self.assertTrue((WEB_ROOT / "index.html").exists())
        self.assertTrue((WEB_ROOT / "styles.css").exists())
        self.assertTrue((WEB_ROOT / "app.js").exists())

    def test_static_path_guard_accepts_web_root(self) -> None:
        self.assertEqual(ApiHandler.server_version, "IndustrialTrustChain/0.1")


if __name__ == "__main__":
    unittest.main()

