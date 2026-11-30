#!/usr/bin/env python3
"""Regression checks for the twentieth Facebook quote-card content."""

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("render_twentieth_round_quote_cards.py")


def load_renderer():
    spec = importlib.util.spec_from_file_location("twentieth_renderer", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TwentiethRoundContentTest(unittest.TestCase):
    def test_contains_the_two_approved_headlines(self):
        renderer = load_renderer()

        self.assertEqual(
            renderer.CARDS["apologize-first"][0],
            "沒做錯事，卻習慣先說對不起",
        )
        self.assertEqual(
            renderer.CARDS["quiet-after-gathering"][0],
            "熱鬧散場後，突然安靜下來",
        )


if __name__ == "__main__":
    unittest.main()
