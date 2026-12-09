import json, re
from collections import defaultdict
gt = json.load(open('ground_truth.json'))['funds']
thematic = ['aiq','arty','chat','wtai']
def norm(n):
    n = n.lower(); n = re.sub(r'[-,.]', ' ', n)
    n = re.sub(r'\b(inc|corp|co|ltd|plc|nv|class a|cl a|a|adr|sp|w/i|manufacturing|manufacturer|holdings|group)\b', ' ', n)
    return re.sub(r'\s+', ' ', n).strip()
by = defaultdict(set)
for f in gt:
    for n, w in gt[f]['top10']: by[norm(n)].add((f, n))
print('company in top-10 of 3+ funds | funds | distinct raw spellings (case-sensitive)')
for k, v in sorted(by.items()):
    if len(v) >= 3:
        sp = {n for _, n in v}
        print(f'  {k}: {len(v)} funds, {len(sp)} spellings: {sorted(sp)}')
# exact string join vs normalised join, pairs of funds sharing a company
def pairs(keyf):
    d = defaultdict(set)
    for f in gt:
        for n, w in gt[f]['top10']: d[keyf(n)].add(f)
    return sum(len(v)*(len(v)-1)//2 for v in d.values())
print('fund-pair/company links found by exact string:', pairs(lambda n: n), '| after normalisation:', pairs(norm))
print('\nper fund: top10 sum, IT sector %')
for f in gt: print(f, round(sum(w for _, w in gt[f]['top10']), 2), gt[f]['it_sector_pct'])
core = set(by) 
t4 = [set(norm(n) for n, _ in gt[f]['top10']) for f in thematic]
print('\nnames in top-10 of 2+ of the 4 AI-theme funds:', sorted(k for k in core if sum(k in s for s in t4) >= 2))
print('AIEQ top-10 names also in any AI-theme top-10:', sorted(set(norm(n) for n, _ in gt['aieq']['top10']) & set().union(*t4)))
