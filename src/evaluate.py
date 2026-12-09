import json, re
import sys
sys.path.insert(0, 'src')
from extract import extract
V1 = len(sys.argv) > 1 and sys.argv[1] == 'v1'
gt = json.load(open('ground_truth.json'))['funds']
funds = ['aiq','arty','chat','wtai','aieq']
rows, tot, ok = [], 0, 0
fails = []
for f in funds:
    e = extract(f'data/{f}.pdf', V1); g = gt[f]
    for k in ['ticker','as_of','expense_ratio_pct','n_holdings']:
        tot += 1; good = e[k] == g[k]; ok += good
        if not good: fails.append((f, k, e[k], g[k]))
    gset = {(n, w) for n, w in g['top10']}
    eset = {(n, w) for n, w in e['top10']}
    for n, w in gset:
        tot += 1; good = (n, w) in eset; ok += good
        if not good: fails.append((f, 'top10 pair missing', None, (n, w)))
    for n, w in eset - gset: fails.append((f, 'top10 pair wrong', (n, w), None))
print(f'field-level accuracy: {ok}/{tot} = {ok/tot:.1%}')
for x in fails: print('FAIL', x)
