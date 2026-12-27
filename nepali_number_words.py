#!/usr/bin/env python3
"""Convert numbers to Nepali words, Devanagari digits, and lakh grouping.

Nepali counts in the South Asian system: saya (100), hajar (1,000),
lakh (100,000), karod (10,000,000), arab (1,000,000,000),
kharba (100,000,000,000). Numbers under 100 are mostly irregular,
so they live in a table.

No dependencies. Python 3.8+.

Examples:
    $ python3 nepali_number_words.py 1234567
    1234567 = बाह्र लाख चौंतीस हजार पाँच सय सडसट्ठी (bahra lakh chauntis hajar paanch saya sarsathi)

    $ python3 nepali_number_words.py --group 1234567
    12,34,567
"""

import argparse
import sys

# (roman, devanagari) for 0-99. Romanisation varies by writer; these are
# common spellings, kept consistent rather than "the only correct" ones.
UNDER_100 = [
    ("sunya", "शून्य"), ("ek", "एक"), ("dui", "दुई"), ("tin", "तीन"),
    ("char", "चार"), ("paanch", "पाँच"), ("chha", "छ"), ("saat", "सात"),
    ("aath", "आठ"), ("nau", "नौ"), ("das", "दस"), ("eghara", "एघार"),
    ("bahra", "बाह्र"), ("tehra", "तेह्र"), ("chaudha", "चौध"),
    ("pandhra", "पन्ध्र"), ("sohra", "सोह्र"), ("satra", "सत्र"),
    ("athara", "अठार"), ("unnais", "उन्नाइस"), ("bis", "बीस"),
    ("ekkais", "एक्काइस"), ("bais", "बाइस"), ("teis", "तेइस"),
    ("chaubis", "चौबीस"), ("pachchis", "पच्चीस"), ("chhabbis", "छब्बीस"),
    ("sattais", "सत्ताइस"), ("athais", "अठ्ठाइस"), ("unantis", "उनन्तीस"),
    ("tis", "तीस"), ("ektis", "एकतीस"), ("battis", "बत्तीस"),
    ("tettis", "तेत्तीस"), ("chauntis", "चौंतीस"), ("paintis", "पैंतीस"),
    ("chhattis", "छत्तीस"), ("saintis", "सैंतीस"), ("artis", "अडतीस"),
    ("unanchalis", "उनन्चालीस"), ("chalis", "चालीस"),
    ("ekchalis", "एकचालीस"), ("bayalis", "बयालीस"),
    ("trichalis", "त्रिचालीस"), ("chawalis", "चवालीस"),
    ("paintalis", "पैंतालीस"), ("chhayalis", "छयालीस"),
    ("satchalis", "सतचालीस"), ("archalis", "अडचालीस"),
    ("unanchaas", "उनन्चास"), ("pachaas", "पचास"), ("ekaunna", "एकाउन्न"),
    ("baunna", "बाउन्न"), ("tripanna", "त्रिपन्न"), ("chauunna", "चौवन्न"),
    ("pachpanna", "पचपन्न"), ("chhapanna", "छपन्न"),
    ("santaunna", "सन्ताउन्न"), ("athaunna", "अन्ठाउन्न"),
    ("unansathi", "उनन्साठी"), ("sathi", "साठी"), ("eksathi", "एकसट्ठी"),
    ("baisathi", "बयसट्ठी"), ("trisathi", "त्रिसट्ठी"),
    ("chausathi", "चौसट्ठी"), ("painsathi", "पैंसट्ठी"),
    ("chhaisathi", "छयसट्ठी"), ("sarsathi", "सडसट्ठी"),
    ("arsathi", "अडसट्ठी"), ("unansattari", "उनन्सत्तरी"),
    ("sattari", "सत्तरी"), ("ekhattar", "एकहत्तर"), ("bahattar", "बहत्तर"),
    ("trihattar", "त्रिहत्तर"), ("chauhattar", "चौहत्तर"),
    ("pachhattar", "पचहत्तर"), ("chhahettar", "छयहत्तर"),
    ("sathattar", "सतहत्तर"), ("athhattar", "अठहत्तर"),
    ("unansi", "उनासी"), ("asi", "असी"), ("ekasi", "एकासी"),
    ("bayasi", "बयासी"), ("triyasi", "त्रियासी"), ("chaurasi", "चौरासी"),
    ("pachasi", "पचासी"), ("chhayasi", "छयासी"), ("satasi", "सतासी"),
    ("athasi", "अठासी"), ("unannabbe", "उनान्नब्बे"), ("nabbe", "नब्बे"),
    ("ekanabbe", "एकान्नब्बे"), ("bayanabbe", "बयान्नब्बे"),
    ("triyanabbe", "त्रियान्नब्बे"), ("chauranabbe", "चौरान्नब्बे"),
    ("pachanabbe", "पन्चान्नब्बे"), ("chhayanabbe", "छयान्नब्बे"),
    ("santanabbe", "सन्तान्नब्बे"), ("athanabbe", "अन्ठान्नब्बे"),
    ("unansaya", "उनान्सय"),
]

# Largest first. Each scale's coefficient is always under 100 (under 10
# for saya), because the next scale up is 100x (10x for hajar over saya).
SCALES = [
    (100_000_000_000, "kharba", "खर्ब"),
    (1_000_000_000, "arab", "अर्ब"),
    (10_000_000, "karod", "करोड"),
    (100_000, "lakh", "लाख"),
    (1_000, "hajar", "हजार"),
    (100, "saya", "सय"),
]

MAX_SUPPORTED = 100 * SCALES[0][0] - 1  # just under 100 kharba

DEVANAGARI_DIGITS = str.maketrans("0123456789", "०१२३४५६७८९")


def to_words(n, script="roman"):
    """Return n in Nepali words. script is 'roman' or 'devanagari'."""
    if script not in ("roman", "devanagari"):
        raise ValueError("script must be 'roman' or 'devanagari'")
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError("n must be an int")
    if abs(n) > MAX_SUPPORTED:
        raise ValueError(f"only numbers up to {MAX_SUPPORTED} are supported")
    idx = 0 if script == "roman" else 1
    if n < 0:
        minus = "rinatmak" if script == "roman" else "ऋणात्मक"
        return f"{minus} {to_words(-n, script)}"
    if n < 100:
        return UNDER_100[n][idx]

    parts = []
    for value, roman, devanagari in SCALES:
        if n >= value:
            coefficient, n = divmod(n, value)
            parts.append(f"{UNDER_100[coefficient][idx]} {roman if idx == 0 else devanagari}")
    if n:
        parts.append(UNDER_100[n][idx])
    return " ".join(parts)


def to_devanagari_digits(n):
    """1234 -> '१२३४' (sign and grouping commas are kept as-is)."""
    return str(n).translate(DEVANAGARI_DIGITS)


def group_lakh(n):
    """Group digits the Nepali/South Asian way: 1234567 -> '12,34,567'."""
    sign = "-" if n < 0 else ""
    digits = str(abs(n))
    if len(digits) <= 3:
        return sign + digits
    head, tail = digits[:-3], digits[-3:]
    groups = []
    while len(head) > 2:
        groups.append(head[-2:])
        head = head[:-2]
    groups.append(head)
    return sign + ",".join(reversed(groups)) + "," + tail


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Convert numbers to Nepali words (roman + Devanagari), "
                    "Devanagari digits, or lakh-style digit grouping.")
    parser.add_argument("numbers", nargs="+", type=int, metavar="N",
                        help="one or more whole numbers")
    parser.add_argument("--group", action="store_true",
                        help="print lakh-style grouping instead of words")
    parser.add_argument("--digits", action="store_true",
                        help="print Devanagari digits instead of words")
    args = parser.parse_args(argv)

    for n in args.numbers:
        try:
            if args.group:
                print(f"{n} = {group_lakh(n)}")
            elif args.digits:
                print(f"{n} = {to_devanagari_digits(n)}")
            else:
                print(f"{n} = {to_words(n, 'devanagari')} ({to_words(n)})")
        except ValueError as exc:
            print(f"{n}: {exc}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
