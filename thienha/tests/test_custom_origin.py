from evennia.utils.test_resources import EvenniaTestCase
from ai.gateway import process_custom_origin


class CustomOriginTest(EvenniaTestCase):
    def test_process_custom_origin_empty(self):
        result = process_custom_origin("")
        self.assertIn("bonus", result)
        self.assertIn("message", result)

    def test_process_custom_origin_valid(self):
        result = process_custom_origin("Tôi là một nhà tu hành giỏi kiếm thuật")
        self.assertIn("bonus", result)
        self.assertIsInstance(result["bonus"], dict)

    def test_process_custom_origin_clamp(self):
        # AI may return out-of-range; method should clamp
        result = process_custom_origin("Mô tả với stats cực cao 999")
        for k, v in result["bonus"].items():
            self.assertGreaterEqual(v, 0)
            self.assertLessEqual(v, 5)