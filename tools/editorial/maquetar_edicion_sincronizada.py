#!/usr/bin/env python3
"""Compose the illustrated edition directly from the canonical Markdown.
Dependencies: Python 3, pandoc, reportlab, Pillow, PyMuPDF, Noto Serif and DejaVu Sans.
Usage: python maquetar_edicion_sincronizada.py --master ... --assets ... --manifest ... --map ... --output ...
The historical source bundle supplies ONLY original art and selected decorative functions.
"""
import argparse, ast, hashlib, html, json, re, subprocess, tempfile
from pathlib import Path
from collections import Counter
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.utils import ImageReader
from PIL import Image
import fitz

p=argparse.ArgumentParser(description=__doc__)
for n in ['master','assets','manifest','map','output']: p.add_argument('--'+n, required=True, type=Path)
a=p.parse_args()
manifest=json.loads(a.manifest.read_text())
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
assets={}
for k,v in manifest['assets'].items():
    path=a.assets/v['path']
    if digest(path)!=v['sha256']: raise ValueError('Hash de arte no coincide: '+k)
    assets[k]=path
assert digest(a.map)==manifest['map']['sha256'], 'Mapa distinto del canónico'
src=a.master.read_text(encoding='utf-8')
# Only change Markdown block boundaries in memory, never the canonical document.
lines=src.splitlines(); normalized=[]
for i,line in enumerate(lines):
    table=line.strip().startswith('|') and line.strip().endswith('|')
    prev=i and lines[i-1].strip().startswith('|') and lines[i-1].strip().endswith('|')
    if table and not prev and normalized and normalized[-1].strip(): normalized.append('')
    if not table and prev and line.strip(): normalized.append('')
    normalized.append(line)
blocks=json.loads(subprocess.run(['pandoc','-f','gfm','-t','json'],input='\n'.join(normalized).encode(),stdout=subprocess.PIPE,check=True).stdout)['blocks']
W,H=612,792; LEFT,RIGHT,BOTTOM,TOP=50,562,51,733; WIDTH=RIGHT-LEFT
GAP=20; COLW=(WIDTH-GAP)/2
INK=HexColor('#30251c'); GOLD=HexColor('#a67832'); LIGHT=HexColor('#f6d58e'); DARK=HexColor('#694316')
BLUE=HexColor('#183a4e'); SOFT=HexColor('#8e744b'); CREAM=HexColor('#f8ebce')
fontroot=Path('/usr/share/fonts/truetype/noto')
for name,f in [('Body','NotoSerif-Regular.ttf'),('Bold','NotoSerif-Bold.ttf'),('Display','NotoSerifDisplay-Bold.ttf'),('Italic','NotoSerif-Italic.ttf'),('BoldItalic','NotoSerif-BoldItalic.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(fontroot/f)))
pdfmetrics.registerFont(TTFont('Symbols','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='Bold',italic='Italic',boldItalic='BoldItalic')
# Extract only previously used decoration functions, no top-level historical code or text.
approved_functions={'compass','flour','star','filigree','refined_frame','running','divider'}
nodes=[x for x in ast.parse(assets['style'].read_text()).body if isinstance(x,ast.FunctionDef) and x.name in approved_functions]
assert len(nodes)==len(approved_functions)
exec(compile(ast.Module(body=nodes,type_ignores=[]), '<decoración histórica>','exec'))
def style(name,size,lead,**kw):
    return ParagraphStyle(name,fontName=kw.pop('fontName','Body'),fontSize=size,leading=lead,textColor=kw.pop('textColor',INK),splitLongWords=1,**kw)
body=style('Texto',10,14.2,spaceAfter=5.2)
liststyle=style('Lista',10,14.2,leftIndent=12,firstLineIndent=-11,spaceAfter=3.6)
quote=style('Cita',10,14.2,fontName='Italic',leftIndent=10,rightIndent=6,spaceAfter=6)
heads={1:style('Parte',25,31,fontName='Display',textColor=BLUE,spaceAfter=14),2:style('Capítulo',21,26,fontName='Display',textColor=BLUE,spaceAfter=11),3:style('Sección',14.5,17.8,fontName='Display',textColor=BLUE,spaceBefore=4,spaceAfter=6),4:style('Subsección',12.5,15.3,fontName='Bold',textColor=BLUE,spaceBefore=3,spaceAfter=5),5:style('Epígrafe',11.5,14.3,fontName='Bold',textColor=BLUE,spaceBefore=3,spaceAfter=5),6:style('Epígrafe menor',11,14,fontName='Bold',textColor=BLUE,spaceAfter=4)}
cellstyles={False:style('Celda',9.3,12.1),True:style('Cabecera',9.3,12.1,fontName='Bold',textColor=HexColor('#fff5dc'))}
def escaped(s):
    return ''.join('<font name="Symbols">'+html.escape(c)+'</font>' if c in '→−≥≤' else html.escape(c) for c in s)
def inline(xs,rich=True):
    out=[]
    for v in xs:
        t,c=v['t'],v.get('c')
        if t=='Str': out.append(escaped(c) if rich else c)
        elif t in ['Space','SoftBreak']:out.append(' ')
        elif t=='LineBreak':out.append('<br/>' if rich else ' ')
        elif t in ['Strong','Emph']:
            tag={'Strong':'b','Emph':'i'}[t]
            v=inline(c,rich);out.append(f'<{tag}>{v}</{tag}>' if rich else v)
        elif t=='Code':out.append(escaped(c[1]) if rich else c[1])
        else:raise ValueError('Inline no soportado: '+t)
    return ''.join(out)
def plain_blocks(bs):return ' '.join(inline(b['c'],False) for b in bs if b['t'] in ['Plain','Para'])
expected=[]; tablecount=0; datarows=0; cells=0
def paragraph(v,st=body,prefix=''):
    expected.append(inline(v,False))
    return Paragraph(escaped(prefix)+inline(v),st)
def flow(bs,base_style=body):
    for b in bs:
        t,c=b['t'],b.get('c')
        if t in ['Plain','Para']:yield (paragraph(c,base_style),False)
        elif t=='Header':
            yield (paragraph(c[2],heads[min(6,c[0])]),True)
        elif t=='BlockQuote':yield from flow(c,quote)
        elif t in ['BulletList','OrderedList']:
            start=1 if t=='BulletList' else c[0][0]
            items=c if t=='BulletList' else c[1]
            for n,item in enumerate(items,start):
                first=True
                for ib in item:
                    if ib['t'] in ['Plain','Para']:
                        yield (paragraph(ib['c'],liststyle,('•  ' if t=='BulletList' else f'{n}.  ') if first else ''),False)
                        first=False
                    else:yield from flow([ib],liststyle)
        else:raise ValueError('Bloque no soportado: '+t)

tmp=tempfile.TemporaryDirectory()
work=Path(tmp.name); raw=work/'body.pdf'
C=canvas.Canvas(str(raw),pagesize=(W,H),pageCompression=1)
C.setTitle('Tierra Mágica — Manual básico'); C.setAuthor('Tierra Mágica')
paper=ImageReader(str(assets['paper']))
page=0; y=TOP; started=False; section='Manual básico'; toc=[]; pictures=[]; race_openings=[]; page_content=0
def background(num):
    C.drawImage(paper,0,0,W,H);refined_frame(num);running(section[:94])
def finish():
    global started
    if started:C.showPage();started=False
def start():
    global page,y,started,page_content
    if started:finish()
    page+=1; y=TOP;started=True;page_content=0
    background(page)
def ensure(h):
    global y
    if not started or y-h<BOTTOM:start()
def draw_par(p,x,yy,w):
    _,h=p.wrap(w,10000)
    p.drawOn(C,x,yy-h)
    return yy-h-p.style.spaceAfter
def draw_wide(p,keep=0):
    global y,page_content
    _,h=p.wrap(WIDTH,10000)
    ensure(h+p.style.spaceAfter+keep)
    y=draw_par(p,LEFT,y,WIDTH);page_content+=1
def art_geometry(key,maxheight):
    path=a.map if key=='map' else assets[key]
    with Image.open(path) as im: iw,ih=im.size
    scale=min(WIDTH/iw,maxheight/ih)
    return path,iw*scale,ih*scale
def art(key,maxheight=340,geometry=None):
    global y,page_content
    path,ww,hh=geometry if geometry is not None else art_geometry(key,maxheight)
    ensure(hh+14); x=LEFT+(WIDTH-ww)/2
    C.drawImage(str(path),x,y-hh,ww,hh,mask='auto')
    C.setStrokeColor(GOLD);C.setLineWidth(.65);C.rect(x,y-hh,ww,hh,stroke=1,fill=0)
    pictures.append({'asset':key,'body_page':page});y-=hh+12;page_content+=1
def race_opening(label,inl,lvl):
    heading=paragraph(inl,heads[min(lvl,6)])
    _,heading_height=heading.wrap(WIDTH,10000)
    geometry=art_geometry(label,390)
    # Reserve the exact space needed by both blocks before either is drawn.
    reserved=heading_height+heading.style.spaceAfter+geometry[2]+14
    if reserved>TOP-BOTTOM:
        raise RuntimeError('La apertura no cabe en una página: '+label)
    ensure(reserved)
    heading_page=page
    draw_wide(heading)
    art(label,390,geometry=geometry)
    if page!=heading_page:
        raise RuntimeError('La apertura se separó de su ilustración: '+label)
    race_openings.append({'ascendencia':label,'heading_body_page':heading_page,'art_body_page':page})
    if label+':placa' in assets:art(label+':placa',300)
def column_flow(items):
    global y,page_content
    items=list(items)
    while items:
        if not started or y-BOTTOM<40:start()
        avail=y-BOTTOM
        # Balance shorter bands before a full-width table, preserving reading order.
        heights=[it[0].wrap(COLW,10000)[1]+it[0].style.spaceAfter for it in items]
        total=sum(heights)
        target=avail
        if total<=2*avail:target=max(min(avail,total/2+9),min(avail,max(heights)))
        # Very short groups use the full line width.
        if total<65:
            for pp,_ in items:draw_wide(pp)
            return
        outys=[]; consumed=0
        for col in range(2):
            yy=y; x=LEFT+col*(COLW+GAP); limit=y-target if col==0 else BOTTOM
            while items:
                pp,heading=items[0]; h=pp.wrap(COLW,10000)[1]; after=pp.style.spaceAfter
                # Keep a heading with at least the next two lines of text.
                reserve=0
                if heading and len(items)>1:reserve=min(items[1][0].wrap(COLW,10000)[1]+items[1][0].style.spaceAfter,31)
                if yy-h-after-reserve>=limit-.05:
                    yy=draw_par(pp,x,yy,COLW);items.pop(0);consumed+=1;page_content+=1
                elif heading:break
                else:
                    available=yy-limit-after
                    parts=pp.split(COLW,available) if available>27 else []
                    if not parts:break
                    if len(parts)==1 and parts[0] is pp:break
                    yy=draw_par(parts[0],x,yy,COLW)
                    items[:1]=[(part,False) for part in parts[1:]];consumed+=1;page_content+=1
                    break
            outys.append(yy)
            if not items:break
        y=min(outys)
        if items:
            if consumed==0 and avail>=TOP-BOTTOM-1:raise RuntimeError('Párrafo demasiado alto')
            start()
def row_cells(row):return row[1]
def table_flow(t):
    global y,tablecount,datarows,cells,page_content
    attr,caption,colspec,head,bodies,foot=t
    tablecount+=1
    header=list(head[1]); rows=list(header)
    for b in bodies:rows+=b[2]+b[3]
    rows+=foot[1]
    datarows+=len(rows)-len(header)
    n=len(colspec); data=[]; texts=[]
    for i,row in enumerate(rows):
        rr=[];tt=[]
        for cell in row_cells(row):
            if cell[2:4]!=[1,1]: raise ValueError('Span no soportado')
            bs=cell[4]; vals=[];ps=[]
            for block in bs:
                if block['t'] not in ['Plain','Para']:raise ValueError('Bloque de celda '+block['t'])
                vals.append(inline(block['c'],False));ps.append(inline(block['c']))
            txt=' '.join(vals);tt.append(txt);expected.append(txt);cells+=1
            rr.append(Paragraph('<br/>'.join(ps) or ' ',cellstyles[i<len(header)]))
        if len(rr)!=n:raise ValueError('Ancho inconsistente de tabla')
        data.append(rr);texts.append(tt)
    # Space follows content; preserve whole words in cells. A table wider than
    # Carta is divided into consecutive column groups, repeating its first
    # column to retain row identity instead of shrinking or truncating text.
    import math
    weights=[]; minima=[]
    for c in range(n):
        lengths=sorted(len(x[c]) for x in texts)
        q=lengths[min(len(lengths)-1,int(.8*len(lengths)))]
        longest=max((pdfmetrics.stringWidth(w,'Bold',9.3) for r in texts for w in r[c].split()),default=0)
        minimum=max(23,longest+10);minima.append(minimum)
        weights.append(max(1.3,math.sqrt(max(2,q))))
    groups=[]; group=[]
    for i in range(n):
        if group and sum(minima[k] for k in group)+minima[i]>WIDTH:
            groups.append(group);group=[0]
        group.append(i)
    if group:groups.append(group)
    for group in groups:
        mins=[minima[k] for k in group]; ws=[weights[k] for k in group]
        if sum(mins)>WIDTH:mins=[m*WIDTH/sum(mins) for m in mins]
        rest=max(0,WIDTH-sum(mins)); widths=[m+rest*w/sum(ws) for m,w in zip(mins,ws)]
        # Recreate paragraphs: ReportLab may mutate cells during splitting.
        selected=[[Paragraph(data[i][k].text,cellstyles[i<len(header)]) for k in group] for i in range(len(data))]
        tbl=Table(selected,colWidths=widths,repeatRows=len(header),splitByRow=1,splitInRow=1,hAlign='LEFT')
        tbl.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,len(header)-1),BLUE),('ROWBACKGROUNDS',(0,len(header)),(-1,-1),[HexColor('#fff5df'),HexColor('#f0e2c4')]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),('GRID',(0,0),(-1,-1),.35,HexColor('#bda47a'))]))
        if not started:start()
        while tbl:
            avail=y-BOTTOM
            h=tbl.wrap(WIDTH,avail)[1]
            if h<=avail:
                tbl.drawOn(C,LEFT,y-h); y-=h+9;page_content+=1;break
            pieces=tbl.split(WIDTH,avail) if avail>45 else []
            if not pieces:
                if avail>=TOP-BOTTOM-1:raise RuntimeError('Tabla demasiado alta para dividir: '+str(tablecount))
                start();continue
            part=pieces[0];h=part.wrap(WIDTH,avail)[1];part.drawOn(C,LEFT,y-h);page_content+=1
            if len(pieces)==1: y-=h+9;break
            tbl=pieces[1];start()
# Compose text and each table exactly once in the sequence of the source.
pending=[]; racekeys=set(k for k in assets if k in ['Humanos','Enanos','Élficos','Orcos','Goblinoides','Terios / Anihombres','Feéricos','Ankar','Cristálidos','Verdantes','Micelios','Coralios'])
deities=['Eïra','Khorun','Varkor','Aster','Ilyr','Nereth','Vaelun','Aurea','Nemor','Oria','Vael','Selene']
def flush():
    global pending
    if pending:column_flow(pending);pending=[]
for b in blocks:
    t,c=b['t'],b.get('c')
    if t=='Header':
        lvl,_,inl=c;label=inline(inl,False)
        if lvl<=2 or label in racekeys:
            flush()
            if lvl<=2:
                if started and page_content and (lvl==1 or (lvl==2 and re.match(r'^\d+\.',label))):
                    if not (section.startswith('PARTE I —') and page_content==1):finish()
                section=label
                if not started:start()
                toc.append((lvl,label,page))
                draw_wide(paragraph(inl,heads[lvl]),25)
                if lvl==1 and label.startswith('PARTE II'):art('map',390)
                if lvl==2:
                    for i,name in enumerate(deities,26):
                        if label.startswith(f'{i}. {name}'):art(name,515);break
            else:
                race_opening(label,inl,lvl)
        else:pending+=list(flow([b]))
    elif t=='Table':flush();table_flow(c)
    elif t=='HorizontalRule':
        flush();ensure(20);divider(LEFT,y-8,WIDTH);y-=20
    else:pending+=list(flow([b]))
flush();finish();C.save()
if Counter(op['ascendencia'] for op in race_openings)!=Counter(racekeys):
    raise RuntimeError('Faltan aperturas de ascendencias o hay duplicadas')
assert tablecount==sum(1 for b in blocks if b['t']=='Table')
# Generate cover and actual index separately. Body pages have their own printed folio,
# front matter is unnumbered. PDF bookmarks include all chapter and part destinations.
front=work/'front.pdf'
C=canvas.Canvas(str(front),pagesize=(W,H),pageCompression=1)
with Image.open(assets['cover']) as im:iw,ih=im.size
scale=min(W/iw,H/ih);ww,hh=iw*scale,ih*scale
C.setFillColor(BLUE);C.rect(0,0,W,H,stroke=0,fill=1);C.drawImage(str(assets['cover']),(W-ww)/2,(H-hh)/2,ww,hh);C.showPage()
links=[];front_pages=1
idx=style('Índice',10.3,14,fontName='Body',textColor=INK)
idxpart=style('Parte índice',12,16,fontName='Bold',textColor=BLUE)
def index_page():
    global front_pages
    front_pages+=1;C.drawImage(paper,0,0,W,H);refined_frame(None);running('Índice')
    draw_par(Paragraph('Índice general',heads[1]),LEFT,TOP,WIDTH)
    return TOP-43
yy=index_page()
for lvl, label, dest in toc:
    pp=Paragraph(escaped(label),idxpart if lvl==1 else idx)
    h=pp.wrap(WIDTH-44,10000)[1]+5
    if yy-h<BOTTOM:C.showPage();yy=index_page()
    draw_par(pp,LEFT,yy,WIDTH-44)
    C.setFont('Bold',10);C.setFillColor(BLUE);C.drawRightString(RIGHT,yy-11,str(dest))
    links.append((front_pages-1,[LEFT,H-yy,RIGHT,H-yy+h],dest)); yy-=h
C.showPage();C.save()
result=fitz.open(front);bodydoc=fitz.open(raw);result.insert_pdf(bodydoc)
outlines=[]
for lvl,label,dest in toc:
    outlines.append([lvl,label,front_pages+dest])
result.set_toc(outlines)
result.set_page_labels([{'startpage':0,'prefix':'Portada'},{'startpage':1,'style':'r','firstpagenum':1},{'startpage':front_pages,'style':'D','firstpagenum':1}])
for fp,rect,dest in links:result[fp].insert_link({'kind':fitz.LINK_GOTO,'from':fitz.Rect(rect),'page':front_pages+dest-1,'to':fitz.Point(0,0)})
result.set_metadata({'title':'Tierra Mágica — Manual básico','author':'Tierra Mágica','subject':'Manual de juego de rol'})
result.save(a.output,garbage=4,deflate=True)
# The original master remains the single textual source. Audit counts and extraction.
def tokens(s):return Counter(re.findall(r'[^\W_]+(?:[’\'][^\W_]+)?',s.casefold(),flags=re.UNICODE))
expected_tokens=tokens(' '.join(expected));actual_tokens=Counter()
outbounds=[]; replacement=0
for pi,pg in enumerate(result):
    if pi<front_pages:continue
    txt=pg.get_text();actual_tokens.update(tokens(txt));replacement+=txt.count('\ufffd')
    for block in pg.get_text('dict')['blocks']:
        if block['type']!=0:continue
        for line in block['lines']:
            for span in line['spans']:
                x0,y0,x1,y1=span['bbox']
                if x0<0 or y0<0 or x1>W+.5 or y1>H+.5:outbounds.append([pi+1,span['text'][:80],[x0,y0,x1,y1]])
missing=expected_tokens-actual_tokens
report={'source_sha256':digest(a.master),'pdf_sha256':digest(a.output),'pages':len(result),'front_pages':front_pages,'body_pages':len(bodydoc),'tables':tablecount,'data_rows':datarows,'cells':cells,'main_chapters':sum(1 for lvl,lbl,d in toc if lvl==2 and re.match(r'^\d+\.',lbl)),'illustrations':pictures,'race_openings':race_openings,'outline_entries':len(toc),'expected_words':sum(expected_tokens.values()),'missing_word_occurrences':sum(missing.values()),'missing_words':missing.most_common(60),'replacement_characters':replacement,'out_of_page_spans':outbounds[:100],'out_of_page_span_count':len(outbounds),'pdf_bytes':a.output.stat().st_size}
a.output.with_suffix('.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k not in ['illustrations','race_openings','missing_words','out_of_page_spans']},ensure_ascii=False))
