"""Rule-based extractor for fund factsheets (pilot). Text layer only, no OCR."""
import re, json, sys, datetime
import pymupdf

def load(path):
    d = pymupdf.open(path)
    return "\n".join(p.get_text() for p in d)

def fix_spaces(t):
    # CHAT splits digits with spaces ("0 9 /30/2026", "99. 53 %")
    t = re.sub(r'(?<=\d) (?=[\d/%.])', '', t)
    t = re.sub(r'(?<=[/.]) (?=\d)', '', t)
    return t

def iso(s):
    s = s.replace(' ', '')
    for f in ('%m/%d/%Y', '%m/%d/%y'):
        try: return datetime.datetime.strptime(s, f).date().isoformat()
        except ValueError: pass
    try: return datetime.datetime.strptime(s, '%B%d,%Y').date().isoformat()
    except ValueError: return None

def first(pat, t, g=1, flags=re.I):
    m = re.search(pat, t, flags)
    return m.group(g) if m else None

def top_holdings(t):
    best = []
    for m in re.finditer(r'(TOP 10 HOLDINGS|Top Ten Holdings|TOP HOLDINGS|Top Fund Holdings)', t, re.I):
        cand = _parse(t[m.end():])
        if len(cand) > len(best): best = cand
    return best

def _parse(txt):
    lines = [l.strip() for l in txt.split('\n') if l.strip()]
    out, buf = [], []
    for l in lines:
        if re.fullmatch(r'\d{1,2}\.\d{2}\s?%', l):
            if buf:
                out.append((' '.join(buf[-1:]), float(l.rstrip('% ').strip())))
            buf = []
            if len(out) == 10: break
        else:
            buf.append(l)
    return out

def backward_parse(t):
    """v1 fallback: table text sits BEFORE its heading in reading order (AIEQ)."""
    m = re.search(r'TICKER COMPANY\n% WT\.\nTICKER COMPANY\n% WT\.\n', t)
    if not m: return []
    lines = [l.strip() for l in t[m.end():].split('\n') if l.strip()]
    out, i = [], 0
    while i + 2 < len(lines) and len(out) < 10:
        if re.fullmatch(r'\d{1,2}\.\d{2}\s?%', lines[i+2]):
            out.append((lines[i+1], float(lines[i+2].rstrip('% ')))); i += 3
        else: break
    return out

def extract(path, v1=False):
    t = fix_spaces(load(path))
    r = {}
    r['ticker'] = first(r'^\s*(AIQ|ARTY|CHAT|WTAI|AIEQ)\b', t, flags=re.M)
    d = first(r'as of:?\s*(\d{1,2}/\d{1,2}/\d{2,4}|[A-Z][a-z]+ \d{1,2}, \d{4})', t)
    r['as_of'] = iso(d) if d else None
    er = first(r'Net Expense Ratio\s*([\d.]+)\s*%', t) or first(r'(?:Total )?Expense Ratio\s*:?\s*([\d.]+)\s*%', t)
    r['expense_ratio_pct'] = float(er) if er else None
    n = first(r'(?:Number of Holdings|# Holdings)\s*:?\s*(\d+)', t)
    r['n_holdings'] = int(n) if n else None
    r['top10'] = top_holdings(t)
    if v1 and len(r['top10']) < 10:
        r['top10'] = backward_parse(t) or r['top10']
    return r

if __name__ == '__main__':
    v1 = len(sys.argv) > 1 and sys.argv[1] == 'v1'
    res = {f: extract(f'data/{f}.pdf', v1) for f in ['aiq', 'arty', 'chat', 'wtai', 'aieq']}
    json.dump(res, open('results/extracted_' + ('v1' if v1 else 'v0') + '.json', 'w'), indent=1)
    for k, v in res.items():
        print(k, {a: b for a, b in v.items() if a != 'top10'}, 'top10_n=', len(v['top10']))
        for x in v['top10']: print('   ', x)
