import json,re,sys
from docx import Document
from docx.shared import Pt,Cm,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
S=sys.argv[1]; Q=json.load(open(sys.argv[2],encoding='utf8'))
ex=open(S+'/docs/a5572ca1-__________.docx.txt',encoding='utf8').read().split('\n')
key=open(S+'/docs/165c0404-_____.docx.txt',encoding='utf8').read().split('\n')
# 책 이름(소제목)과 근거
book={};cur=None
for l in ex:
    m=re.match(r'^\s*(\d{1,3})\.\s',l)
    if m: book[int(m.group(1))]=cur
    elif l.strip() and len(l.strip())<=8 and not re.search(r'[:(|]',l): cur=l.strip()
ref={}
for i,l in enumerate(key):
    if re.fullmatch(r'\d{1,3}',l.strip()) and i+2<len(key): ref[int(l)]=key[i+2].strip()
assert len(book)==100 and len(ref)==100, (len(book),len(ref))
CIRC='①②③④'
FONT='맑은 고딕'
def setfont(doc):
    st=doc.styles['Normal'];st.font.name=FONT;st.font.size=Pt(10)
    st.element.rPr.rFonts.set(qn('w:eastAsia'),FONT)
    for s in doc.sections: s.top_margin=s.bottom_margin=Cm(1.6);s.left_margin=s.right_margin=Cm(1.8)
def run(p,t,b=False,size=None,color=None):
    r=p.add_run(t);r.bold=b
    if size:r.font.size=Pt(size)
    if color:r.font.color.rgb=RGBColor.from_string(color)
    r.font.name=FONT;r._element.rPr.rFonts.set(qn('w:eastAsia'),FONT);return r
def para(doc,space=2):
    p=doc.add_paragraph();p.paragraph_format.space_after=Pt(space);p.paragraph_format.space_before=Pt(0);return p
def shade(cell,hexc):
    tcPr=cell._tc.get_or_add_tcPr();sh=OxmlElement('w:shd');sh.set(qn('w:val'),'clear');sh.set(qn('w:color'),'auto');sh.set(qn('w:fill'),hexc);tcPr.append(sh)
def header(doc,sub):
    p=para(doc,0);run(p,'전도회별 집밥프로젝트',True,9,'6B4BF0')
    p=para(doc,4);run(p,sub,True,18)
def text_of(q):
    t=q['text']
    return re.sub(r'\s*\((?:[가-힣]{1,3}\s?\d+:[\d~;: ]+)\)\s*$','',t), (re.search(r'\(([가-힣]{1,3}\s?\d+:[\d~;: ]+)\)\s*$',t) or [None,''])[1]

# ── 시험지
d=Document();setfont(d)
header(d,'성경 기말고사 예상문제 100 (객관식)')
p=para(d,2);run(p,'구약 50문제 + 신약 50문제 · 4지선다 · 문항당 10점 (만점 1000점)',size=10,color='756F96')
p=para(d,10);run(p,'전도회: ________________     이름: ________________     점수: ________ / 1000',size=11)
last=None
for i,q in enumerate(Q,1):
    if i in (1,51):
        p=para(d,4);p.paragraph_format.space_before=Pt(8 if i==1 else 0)
        if i==51: p.paragraph_format.page_break_before=True
        run(p,'구약성경 (1–50)' if i==1 else '신약성경 (51–100)',True,13,'6B4BF0')
    if book[i]!=last:
        last=book[i];p=para(d,2);p.paragraph_format.space_before=Pt(6);run(p,'■ '+last,True,10.5,'2F7BF5')
    t,r=text_of(q)
    p=para(d,1);p.paragraph_format.keep_with_next=True;p.paragraph_format.left_indent=Cm(0.7);p.paragraph_format.first_line_indent=Cm(-0.7)
    run(p,f'{i}. ',True);run(p,t);
    if r: run(p,f'  ({r})',size=9,color='756F96')
    ch=q['choices'];mx=max(len(c) for c in ch)
    if mx>20:
        for k,c in enumerate(ch):
            p=para(d,0 if k<3 else 5);p.paragraph_format.left_indent=Cm(1.0);run(p,f'{CIRC[k]} {c}')
    elif mx>8:
        for k in (0,2):
            p=para(d,0 if k==0 else 5);p.paragraph_format.left_indent=Cm(1.0);p.paragraph_format.tab_stops.add_tab_stop(Cm(9.0))
            run(p,f'{CIRC[k]} {ch[k]}	{CIRC[k+1]} {ch[k+1]}')
    else:
        p=para(d,5);p.paragraph_format.left_indent=Cm(1.0)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(5.4));p.paragraph_format.tab_stops.add_tab_stop(Cm(9.8));p.paragraph_format.tab_stops.add_tab_stop(Cm(14.2))
        run(p,'\t'.join(f'{CIRC[k]} {c}' for k,c in enumerate(ch)))
d.save(sys.argv[3])

# ── 답지
d=Document();setfont(d)
header(d,'성경 기말고사 예상문제 100 · 정답 및 출처')
p=para(d,8);run(p,'객관식(4지선다) · 문항당 10점 · 만점 1000점',size=10,color='756F96')
for part,rng in (('구약 (1–50)',range(1,51)),('신약 (51–100)',range(51,101))):
    p=para(d,4);p.paragraph_format.space_before=Pt(6)
    if part.startswith('신약'): p.paragraph_format.page_break_before=True
    run(p,part,True,13,'6B4BF0')
    nums=list(rng);half=25
    tb=d.add_table(rows=1+half,cols=7);tb.style='Table Grid';tb.alignment=WD_TABLE_ALIGNMENT.CENTER
    W=[Cm(1.1),Cm(5.0),Cm(2.3),Cm(0.3),Cm(1.1),Cm(5.0),Cm(2.3)]
    for ci,h in enumerate(['번호','정답','근거','','번호','정답','근거']):
        c=tb.rows[0].cells[ci];c.text='';
        if h: run(c.paragraphs[0],h,True,9.5);shade(c,'EDE9FF')
    for r in range(half):
        for g,n in enumerate((nums[r],nums[r+half])):
            q=Q[n-1];ans=f"{CIRC[q['answer']]} {q['choices'][q['answer']]}"
            cells=tb.rows[r+1].cells[g*4:g*4+3]
            for c,val,b in zip(cells,[str(n),ans,ref[n]],[True,False,False]):
                c.text='';run(c.paragraphs[0],val,b,9)
    tb.autofit=False
    for ci,col in enumerate(tb.columns): col.width=W[ci]
    for row in tb.rows:
        for ci,c in enumerate(row.cells):
            c.width=W[ci]
            if ci==3:
                tcPr=c._tc.get_or_add_tcPr();b=OxmlElement('w:tcBorders')
                for e in ('top','bottom'):
                    x=OxmlElement('w:'+e);x.set(qn('w:val'),'nil');b.append(x)
                tcPr.append(b)
# 정답 번호만 한눈에
p=para(d,4);p.paragraph_format.space_before=Pt(12);run(p,'빠른 채점표 (정답 번호)',True,12,'6B4BF0')
tb=d.add_table(rows=10,cols=10);tb.style='Table Grid'
for i,q in enumerate(Q):
    c=tb.rows[i//10].cells[i%10];c.text='';run(c.paragraphs[0],f'{i+1}. {CIRC[q["answer"]]}',False,9)
d.save(sys.argv[4])
print('ok')
