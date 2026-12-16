"""Regression checks for the twenty-second Facebook quote-card content."""

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("render_twenty_second_round_quote_cards.py")


def load_renderer():
    spec = importlib.util.spec_from_file_location("twenty_second_renderer", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TwentySecondRoundContentTest(unittest.TestCase):
    def test_contains_the_two_approved_headlines(self):
        renderer = load_renderer()
        self.assertEqual(renderer.CARDS["just-want-to-stay-home"][0], "別人都有約，我只想待在家")
        self.assertEqual(renderer.CARDS["dont-know-what-i-want"][0], "不知道自己想要什麼")


if __name__ == "__main__":
    unittest.main()
