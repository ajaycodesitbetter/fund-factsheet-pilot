# Fund factsheet pilot: five AI-themed ETF factsheets

Small pilot for the Mila x MSCI challenge 8 (fund intelligence). Five public fund factsheets, all "as of 30 Sep 2026":
AIQ (Global X), ARTY (iShares), CHAT (Roundhill), WTAI (WisdomTree), AIEQ (Amplify). Downloaded from each issuer's site.
Text-layer extraction only (PyMuPDF plus regex), no OCR needed because all five are born-digital PDFs. Free tools only.

## What was extracted
Ticker, as-of date, expense ratio, number of holdings, top-10 holdings with weights. 14 values per factsheet, 70 in total.
Ground truth: read by eye from the rendered pages (one person, one pass, so it is not independently double-checked).

## Extraction accuracy (same 5 documents the rules were written on, so not a generalisation estimate)
- v0 (first pass): 59 of 70 values correct (84.3%). Ticker, date, expense ratio and holdings count were 20 of 20.
  Failures, all in top-10 holdings:
  - AIEQ: all 10 holdings missed. The table appears BEFORE its "TOP 10 HOLDINGS" heading in the PDF reading order, and uses two columns.
  - WTAI: one name cut short ("Manufacturer ADR" instead of "Taiwan Semiconductor Manufacturer ADR"), because the name wraps over two lines.
- v1 (added a fallback for tables that precede their heading): 69 of 70 (98.6%). The WTAI wrapped name is still wrong.
  The v1 fix was written after seeing the v0 failures, on the same documents, so 98.6% is optimistic.
- Layout traps seen: CHAT splits digits with spaces ("0 9 /30/2026", "99. 53 %") so numbers need cleaning before parsing;
  AIQ's key-information values vanish in a plain layout text dump (labels and values come out separated), and only appear with a different extraction mode.

## Findings across the five funds (checked on the ground-truth values)
- Same company, different spellings. NVIDIA appears in the top 10 of 5 funds in 3 spellings (NVIDIA, NVIDIA Corp, Nvidia Corp).
  Taiwan Semiconductor appears in 3 funds in 3 spellings. Linking by exact string finds 8 fund-pair/company overlaps;
  after simple name normalisation it finds 28.
- Theme vs method. The four AI-theme funds hold 73% to 86% information technology (AIQ 73.17, CHAT 78.36, WTAI 78.57, ARTY 85.99)
  and share names such as Nvidia, Micron, AMD, Microsoft and Alphabet. AIEQ is different: it uses an AI model (IBM Watson / EquBot) to
  pick stocks, and holds only 29.69% information technology; its top 10 includes TE Connectivity, Chubb, Aflac, Tyson Foods and Biogen.
  Only 3 of its top-10 names (Alphabet, Microsoft, Nvidia) appear in the others. So "AI in the fund name" can mean "AI-themed holdings" or "AI-driven selection".
  A classifier that looks only at the name would put AIEQ in the wrong bucket.
- Top-10 concentration ranges from 32.62% (AIQ) to 44.28% (AIEQ).
- Internal inconsistency inside one document: the AIEQ factsheet gives launch date 10/17/2017 in Fund Facts and "Fund inception date: 10/16/2017" in the performance footnote.
  I did not look up which one is right.

## Limits
Five documents, one asset class, one issuer family each, one reader for ground truth. Only top-10 holdings, not the full holdings file.
No claim here about "how much AI exposure" a fund has: that needs a defined taxonomy and full holdings, which this pilot does not have.
Fund factsheets are the issuers' documents, so the PDFs are not redistributed with the code.
