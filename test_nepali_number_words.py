"""Run with: python3 -m unittest -v"""

import unittest

from nepali_number_words import (
    UNDER_100,
    group_lakh,
    to_devanagari_digits,
    to_words,
)


class TestWords(unittest.TestCase):
    def test_table_is_complete(self):
        self.assertEqual(len(UNDER_100), 100)
        self.assertEqual(len({roman for roman, _ in UNDER_100}), 100)

    def test_under_100(self):
        self.assertEqual(to_words(0), "sunya")
        self.assertEqual(to_words(1), "ek")
        self.assertEqual(to_words(19), "unnais")
        self.assertEqual(to_words(99), "unansaya")
        self.assertEqual(to_words(99, "devanagari"), "उनान्सय")

    def test_scales(self):
        self.assertEqual(to_words(100), "ek saya")
        self.assertEqual(to_words(101), "ek saya ek")
        self.assertEqual(to_words(999), "nau saya unansaya")
        self.assertEqual(to_words(1000), "ek hajar")
        self.assertEqual(to_words(100000), "ek lakh")
        self.assertEqual(to_words(10_000_000), "ek karod")
        self.assertEqual(to_words(1_000_000_000), "ek arab")

    def test_mixed_number_both_scripts(self):
        self.assertEqual(
            to_words(1234567),
            "bahra lakh chauntis hajar paanch saya sarsathi")
        self.assertEqual(
            to_words(1234567, "devanagari"),
            "बाह्र लाख चौंतीस हजार पाँच सय सडसट्ठी")

    def test_negative_and_limits(self):
        self.assertEqual(to_words(-5), "rinatmak paanch")
        with self.assertRaises(ValueError):
            to_words(100 * 100_000_000_000)
        with self.assertRaises(TypeError):
            to_words(1.5)
        with self.assertRaises(ValueError):
            to_words(5, "latin")


class TestDigitsAndGrouping(unittest.TestCase):
    def test_devanagari_digits(self):
        self.assertEqual(to_devanagari_digits(2079), "२०७९")
        self.assertEqual(to_devanagari_digits(-42), "-४२")

    def test_group_lakh(self):
        self.assertEqual(group_lakh(999), "999")
        self.assertEqual(group_lakh(1000), "1,000")
        self.assertEqual(group_lakh(100000), "1,00,000")
        self.assertEqual(group_lakh(1234567), "12,34,567")
        self.assertEqual(group_lakh(12345678), "1,23,45,678")
        self.assertEqual(group_lakh(-1234567), "-12,34,567")


if __name__ == "__main__":
    unittest.main()
