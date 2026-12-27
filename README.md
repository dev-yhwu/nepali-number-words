# nepali-number-words

Convert numbers to Nepali words — in Devanagari and romanised Nepali —
plus Devanagari digits and lakh-style digit grouping. One small Python
file, no dependencies.

Nepali counts in the South Asian system (saya, hajar, lakh, karod, arab,
kharba) and the words under 100 are mostly irregular, which is exactly
the part a table is good at.

## Usage

```sh
python3 nepali_number_words.py 1234567
# 1234567 = बाह्र लाख चौंतीस हजार पाँच सय सडसट्ठी (bahra lakh chauntis hajar paanch saya sarsathi)

python3 nepali_number_words.py 100 1000 100000
# 100 = एक सय (ek saya)
# 1000 = एक हजार (ek hajar)
# 100000 = एक लाख (ek lakh)

python3 nepali_number_words.py --group 1234567   # 12,34,567
python3 nepali_number_words.py --digits 2082     # २०८२
```

Or as a library:

```python
from nepali_number_words import to_words, group_lakh, to_devanagari_digits

to_words(99)                    # 'unansaya'
to_words(99, "devanagari")      # 'उनान्सय'
group_lakh(1234567)             # '12,34,567'
to_devanagari_digits(2082)      # '२०८२'
```

Supports whole numbers up to just under 100 kharba, negatives included.
Romanisation varies by writer; the spellings here are common ones, kept
consistent.

## Tests

```sh
python3 -m unittest -v
```

## License

MIT
