"""Build the Word version of the paper in the same plain academic style (Calibri, black headings)."""
import re, subprocess
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
subprocess.run(["python3","prep.py","term_paper.md","/tmp/tp_docx0.md"],check=True)
s=open('/tmp/tp_docx0.md').read()
s=re.sub(r'<p class="cap">(.*?)</p>', lambda m: re.sub(r'<strong>(.*?)</strong>', r'**\1**', m.group(1)), s, flags=re.S)
rep={"| Input | Value used | Source |\n|---|---|---|":"| Input | Value used | Source |\n|"+"-"*20+"|"+"-"*50+"|"+"-"*28+"|",
"| Run | Definition |\n|---|---|":"| Run | Definition |\n|"+"-"*16+"|"+"-"*80+"|",
"| Input | Range | Basis |\n|---|---|---|":"| Input | Range | Basis |\n|"+"-"*34+"|"+"-"*18+"|"+"-"*44+"|",
"|---|---:|---:|---:|---:|---:|---:|---:|":"|"+"-"*30+"|"+"|".join(["-"*9+":"]*7)+"|"}
for a,b in rep.items(): s=s.replace(a,b)
open('/tmp/tp_docx.md','w').write(s)
subprocess.run(["pandoc","/tmp/tp_docx.md","-f","markdown-implicit_figures","-t","docx","-o","Term_Paper_PK-POWER.docx","--resource-path=/home/claude/paper"],check=True)
d=Document('Term_Paper_PK-POWER.docx')
for sec in d.sections:
    sec.page_height=Cm(29.7); sec.page_width=Cm(21.0)
    sec.left_margin=sec.right_margin=Cm(2.5); sec.top_margin=Cm(2.4); sec.bottom_margin=Cm(2.2)
black=RGBColor(0x11,0x11,0x11)
for st in d.styles:
    try:
        if st.type not in (1,2,3): continue
        st.font.name='Calibri'
        rpr=st.element.get_or_add_rPr(); rf=rpr.find(qn('w:rFonts'))
        if rf is None: rf=rpr.makeelement(qn('w:rFonts'),{}); rpr.append(rf)
        for a in ('w:ascii','w:hAnsi','w:cs','w:eastAsia'): rf.set(qn(a),'Calibri')
        for a in ('w:asciiTheme','w:hAnsiTheme','w:cstheme','w:eastAsiaTheme'):
            if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
        if st.name.startswith('Heading') or st.name=='Title':
            st.font.color.rgb=black; st.font.bold=True; st.font.italic=False
            st.font.size=Pt(17) if st.name=='Title' else Pt(12.5)
            st.paragraph_format.space_before=Pt(14); st.paragraph_format.space_after=Pt(5)
        if st.name in ('Hyperlink',): st.font.color.rgb=black
    except Exception: pass
d.styles['Normal'].font.size=Pt(11)
for name in ('Body Text','First Paragraph','Normal'):
    try:
        pf=d.styles[name].paragraph_format; pf.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY; pf.space_after=Pt(6)
    except KeyError: pass
try: d.styles['Title'].paragraph_format.alignment=WD_ALIGN_PARAGRAPH.CENTER
except KeyError: pass
for p in d.paragraphs:
    t=p.text
    if t.startswith(('Figure ','Table ','Key figure.')):
        for r in p.runs: r.font.size=Pt(9.5)
    for r in p.runs: r.font.name='Calibri'
for t in d.tables:
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                p.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.LEFT
                for r in p.runs: r.font.name='Calibri'; r.font.size=Pt(9)
d.save('Term_Paper_PK-POWER.docx')
