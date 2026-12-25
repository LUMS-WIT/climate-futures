import subprocess
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
s=open('blurb.md').read().replace("| | |\n|---|---|","| | |\n|"+"-"*22+"|"+"-"*75+"|")
open('/tmp/blurb_docx.md','w').write(s)
subprocess.run(["pandoc","/tmp/blurb_docx.md","-f","markdown","-t","docx","-o","Project_Blurb_Milestone1.docx"],check=True)
d=Document('Project_Blurb_Milestone1.docx')
for sec in d.sections:
    sec.left_margin=sec.right_margin=Inches(0.6); sec.top_margin=sec.bottom_margin=Inches(0.5)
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
        if st.type==1:
            if st.name.startswith('Heading') or st.name=='Title':
                st.font.color.rgb=black; st.font.bold=True; st.font.size=Pt(13) if st.name=='Title' else Pt(10.5)
                st.paragraph_format.space_before=Pt(4)
            else: st.font.size=Pt(9.5)
            st.paragraph_format.space_after=Pt(3); st.paragraph_format.line_spacing=1.0
        if st.name=='Hyperlink': st.font.color.rgb=black
    except Exception: pass
try: d.styles['Title'].paragraph_format.alignment=WD_ALIGN_PARAGRAPH.CENTER
except KeyError: pass
for t in d.tables:
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                p.paragraph_format.space_after=Pt(0)
                for r in p.runs: r.font.size=Pt(9); r.font.name='Calibri'
inrefs=False
for p in d.paragraphs:
    for r in p.runs: r.font.name='Calibri'
    if p.text.strip()=='References': inrefs=True; continue
    if inrefs:
        for r in p.runs: r.font.size=Pt(8)
        p.paragraph_format.space_after=Pt(1)
d.save('Project_Blurb_Milestone1.docx')
