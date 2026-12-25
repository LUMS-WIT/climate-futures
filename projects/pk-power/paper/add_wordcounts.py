"""Count words in each word-limited section (text only: no headings, figure/table captions,
figures or the Table 1 block) and write the count into the section heading."""
import re, sys
p = sys.argv[1] if len(sys.argv) > 1 else "term_paper.md"
s = open(p).read()
s = re.sub(r" \(\d[\d,]* words\)(?=\n)", "", s)          # remove old counts

def wc(t):
    t = re.sub(r'<div class="keep">.*?</div>', '', t, flags=re.S)
    t = re.sub(r'!\[\]\([^)]*\)', '', t); t = re.sub(r'<[^>]+>', '', t)
    t = re.sub(r'\n\*(?:Figure|Table) \d.*?\*\n', '\n', t, flags=re.S)
    t = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', t); t = re.sub(r'[*#`|]', ' ', t)
    return len([w for w in t.split() if re.search(r'\w', w)])

heads = [m for m in re.finditer(r'^# (Introduction|\d\. .*|Methods note)$', s, flags=re.M)]
nxt = [m.start() for m in re.finditer(r'^# ', s, flags=re.M)]
out, last, counts = [], 0, {}
for m in heads:
    end = min(x for x in nxt if x > m.start())
    n = wc(s[m.end():end])
    counts[m.group(1)[:40]] = n
    out.append(s[last:m.end()] + f" ({n} words)")
    last = m.end()
out.append(s[last:])
open(p, "w").write("".join(out))
for k, v in counts.items(): print(f"{v:5d}  {k}")
