# Fund factsheet extraction pilot

Can a plain rule-based script pull key numbers out of public fund factsheets, and how often is it wrong? This repo measures that on five documents.

Five factsheets of ETFs that put AI in their pitch (four are AI-themed, one uses AI to pick stocks), all dated 30 Sep 2026. 70 values checked by hand against the rendered pages. The extractor is deterministic: Python, PyMuPDF and regular expressions, with no OCR, no LLM and no API cost, so it is a baseline to beat.

I wrote this as a pilot for the Mila x MSCI Institute Student AI Research Challenge, project 8, "Fund intelligence at scale: extracting and validating thematic exposure". It is a baseline, not a framework.

## Results

| Version | Correct values | Accuracy | What went wrong |
|---|---|---|---|
| v0, first pass | 59 / 70 | 84.3% | AIEQ top-10 table missed entirely (10 values). WTAI: one company name cut short. |
| v1, one fix added | 69 / 70 | 98.6% | WTAI company name still wrong. |

The v1 fix was written after I saw the v0 failures, on the same five files. So 98.6% says the fix works on these files. It does not say how the script does on other factsheets.

What was scored per factsheet (14 values): 4 fields (ticker, as-of date, expense ratio, number of holdings) plus 10 top-10 holdings. A holding counts as one value and is correct only if both its name and its weight match exactly. So 70 = 5 funds x 14. In the table below, holdings count and expense ratio are extracted values, the top-10 weight sum is computed from the top-10 weights in `ground_truth.json`, and the IT sector weight was read by hand from each page (not extracted or scored).

| Fund | Issuer | Holdings | Expense ratio | Top-10 weight sum | IT sector weight |
|---|---|---|---|---|---|
| AIQ | Global X | 88 | 0.68% | 32.62% | 73.17% |
| ARTY | iShares | 50 | 0.47% | 43.84% | 85.99% |
| CHAT | Roundhill | 43 | 0.75% | 39.89% | 78.36% |
| WTAI | WisdomTree | 50 | 0.45% | 38.84% | 78.57% |
| AIEQ | Amplify | 161 | 0.75% | 44.28% | 29.69% |

### Failures in detail

- **AIEQ.** In the PDF text order, the holdings table comes before its "TOP 10 HOLDINGS" heading and has two columns (ticker, company). The v0 parser looks after the heading, so it found nothing. v1 adds a fallback that reads backward from a known header pattern.
- **WTAI.** "Taiwan Semiconductor Manufacturer ADR" wraps over two lines, and the parser keeps only the last line, giving "Manufacturer ADR". Not fixed.
- **CHAT.** The text layer splits digits ("0 9 /30/2026", "99. 53 %"). A clean-up step handles it, so this was not a failure, but it shows why numbers need cleaning before parsing.
- **AIQ.** In a plain layout text dump, the key-information values are separated from their labels. They only come out with PyMuPDF's `page.get_text()` default call.

## What I found across the five funds

- **One company, many spellings.** NVIDIA is in the top 10 of all five funds, written three ways (NVIDIA, NVIDIA Corp, Nvidia Corp). Counting, for each company, every pair of funds that hold it in their top 10: matching on exact strings finds 8 such links. After simple name cleaning (lower-casing, dropping words like Inc, Corp, ADR) it finds 28 company-level links across the 10 possible fund pairs. Any cross-fund comparison needs name matching first.
- **"AI" in the name can mean two things.** The four AI-themed funds hold 73% to 86% information technology and share names such as Nvidia, Micron, AMD, Microsoft and Alphabet. AIEQ uses an AI model to choose stocks (its factsheet says its index runs on the IBM Watson platform and is built by EquBot) and holds 29.69% information technology. Its top 10 includes TE Connectivity, Chubb, Aflac, Tyson Foods and Biogen, and only 3 of its names (Alphabet, Microsoft, Nvidia) appear in the other funds' top 10. A filter that looks only at the fund name would treat it like the others.
- **A document can disagree with itself.** The AIEQ factsheet gives a launch date of 10/17/2017 in one place and a fund inception date of 10/16/2017 in another. I did not check which is right.

Full numbers: `results/analyze.txt`. Notes: `REPORT.md`.

## Method

1. Download the factsheets from the issuers' sites (`src/fetch_factsheets.py`; the SHA-256 of each PDF used is in `ground_truth.json`).
2. Read the text layer with PyMuPDF, fix split digits, and pull each field with regular expressions (`src/extract.py`).
3. Compare with `ground_truth.json`, which I typed in by reading the rendered pages (`src/evaluate.py`). Scoring is exact match: name strings must be identical, weights equal as numbers, dates equal as ISO dates.
4. Compare the five funds (`src/analyze.py`).

## Reproduce

```
pip install -r requirements.txt
python src/fetch_factsheets.py     # saves PDFs to data/ (not stored in this repo)
python src/evaluate.py             # v0 rules, prints score and every failure
python src/evaluate.py v1          # v1 rules (adds the table-before-heading fallback)
python src/extract.py [v1]         # writes results/extracted_v0.json or _v1.json
python src/analyze.py
```

The script printed the same SHA-256 hashes as in `ground_truth.json` when I re-ran the download on 9 Dec 2026. Issuers replace these PDFs every month, so later downloads will carry a newer as-of date and will not match. Compare the printed hashes with `source_sha256` in `ground_truth.json`. If a site blocks scripts, save the PDF by hand as `data/<ticker>.pdf`.

Small tests on text fragments shaped like the real text layers (no PDFs needed) are in `tests/`; they cover split digits, the wrapped name, and the table-before-heading case.

Sample output (`results/extracted_v1.json`, abbreviated):

```json
{"wtai": {"ticker": "WTAI", "as_of": "2026-09-30", "expense_ratio_pct": 0.45, "n_holdings": 50,
          "top10": [["Nvidia Corp", 5.07], ["Micron Technology Inc", 5.06], "..."]}}
```

## Limits

- Five documents, all ETF factsheets, all text-layer PDFs. Scanned documents, prospectuses and annual reports are not covered.
- One person made the ground truth, in one pass. It has not been double-checked by a second reader.
- Only top-10 holdings, not full holdings files.
- The extraction rules were tuned on the same five files they are scored on.
- It says nothing about "how much AI exposure" a fund has. That needs a defined taxonomy and full holdings.

## Next steps

A larger set of documents from more issuers, a second reader for ground truth, full holdings files, and validation that checks each extracted value against a second source in the same document (for example, whether top-10 weights sum to the stated total).

## Data and licence

Code, notes, `ground_truth.json` and `results/`: MIT (see `LICENSE`). The factsheet PDFs belong to their issuers and are not included. Sources are the factsheet links in `src/fetch_factsheets.py`.

Author: Ajay Mathuriya, [github.com/ajaycodesitbetter](https://github.com/ajaycodesitbetter)
