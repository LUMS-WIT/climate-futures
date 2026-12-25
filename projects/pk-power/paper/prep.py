"""Turn term_paper.md (or blurb.md) into the build version: captions set as
'**Figure N.** text' in a caption paragraph, and word counts in headings set in lighter type."""
import re, sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src).read()

def cap(m):
    label, rest = m.group(1), m.group(2)
    return f'\n<p class="cap"><strong>{label}</strong> {rest.strip()}</p>\n'
# italic captions: *Figure 3. text* / *Table 1. text*
s = re.sub(r'\n\*((?:Figure|Table) \d+\.)\s(.*?)\*\n', cap, s, flags=re.S)
# key figure caption: **Key figure. title.** rest -> keep bold title, mark paragraph as caption
s = re.sub(r'\n(\*\*Key figure\..*?\*\*.*?)\n</div>', lambda m: '\n<p class="cap">' + re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', m.group(1)) + '</p>\n</div>', s, flags=re.S)
# headings: "(716 words)" in lighter type (HTML only)
if len(sys.argv) > 3 and sys.argv[3] == "html":
    s = re.sub(r'^(# .*?) \((\d[\d,]* words)\)$', r'\1 <span class="wc">(\2)</span>', s, flags=re.M)
open(dst, "w").write(s)
