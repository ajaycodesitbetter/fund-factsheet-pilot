"""Download the five factsheets from the issuers' own sites into data/.
The PDFs are not stored in this repo. Issuers replace these files every month,
so a fresh download will show a later as-of date than 2026-09-30 and will not match ground_truth.json (compare the hashes printed here with source_sha256 in that file).
If a site blocks scripts, download the PDF by hand and save it as data/<ticker>.pdf."""
import os, time, hashlib, urllib.request
URLS = {
 'aiq':  'https://assets.globalxetfs.com/funds/documents/aiq/Fact-Sheet_AIQ.pdf',
 'arty': 'https://www.ishares.com/us/literature/fact-sheet/arty-ishares-future-ai-tech-etf-fund-fact-sheet-en-us.pdf',
 'chat': 'https://www.roundhillinvestments.com/assets/pdfs/chat_factsheet.pdf',
 'wtai': 'https://www.wisdomtree.com/-/media/us-media-files/documents/resource-library/fund-fact-sheets/us-equity/en-us_megatrends_wtai.pdf',
 'aieq': 'https://amplifyetfs.com/wp-content/uploads/files/Amplify_AIEQ_FactSheet.pdf',
}
os.makedirs('data', exist_ok=True)
for k, u in URLS.items():
    req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=60) as r, open(f'data/{k}.pdf', 'wb') as f:
        data = r.read(); f.write(data)
    print('saved', k, hashlib.sha256(data).hexdigest())
    time.sleep(2)
