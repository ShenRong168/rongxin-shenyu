"""Regression checks for the twenty-first Facebook quote-card content."""

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("render_twenty_first_round_quote_cards.py")


def load_renderer():
    spec = importlib.util.spec_from_file_location("twenty_first_renderer", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TwentyFirstRoundContentTest(unittest.TestCase):
    def test_contains_the_three_approved_headlines(self):
        renderer = load_renderer()

        self.assertEqual(
            renderer.CARDS["hard-to-get-up"][0],
            "冬天的早上，起床要用很大的力氣",
        )
        self.assertEqual(
            renderer.CARDS["read-no-reply"][0],
            "訊息已讀，卻一直等不到回覆",
        )
        self.assertEqual(
            renderer.CARDS["harsh-inner-voice"][0],
            "你對自己說話，比對任何人都兇",
        )


if __name__ == "__main__":
    unittest.main()
