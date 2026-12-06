# FinSahayakLM V2 — Dataset Encoding Audit

- **File Inspected**: `data/staging_pilot_corpus.jsonl`
- **Valid UTF-8**: `True` (`raw.decode('utf-8')` succeeded across all 14 rows).
- **Hindi Script Verification**: `hi_sample_ords = [2348, 2330, 2340, 32, 2326]` (genuine Devanagari Unicode `U+092C`, `U+091A`, `U+0924`, `U+0020`, `U+0916`).
- **Gujarati Script Verification**: `gu_sample_ords = [2732, 2714, 2724, 32, 2710]` (genuine Gujarati Unicode `U+0AAC`, `U+0A9A`, `U+0AA4`, `U+0020`, `U+0A96`).
- **NFC Normalization**: `True` (all 14 rows are already NFC-normalized).
- **Conclusion**: **No stored-text corruption exists.** Any mojibake appearance was a terminal/display rendering artifact. No repaired candidate file is required.
