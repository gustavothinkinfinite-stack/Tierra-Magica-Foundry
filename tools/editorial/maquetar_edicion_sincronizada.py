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
import unicodedata
import fitz

p=argparse.ArgumentParser(description=__doc__)
for n in ['master','assets','manifest','map','output']: p.add_argument('--'+n, required=True, type=Path)
p.add_argument('--editorial-root', type=Path, default=Path(__file__).resolve().parents[2],
               help='Raíz del repositorio con los nuevos activos editoriales.')
a=p.parse_args()
manifest=json.loads(a.manifest.read_text())
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
assets={}
for k,v in manifest['assets'].items():
    path=(a.editorial_root if v.get('source')=='repository' else a.assets)/v['path']
    if digest(path)!=v['sha256']: raise ValueError('Hash de arte no coincide: '+k)
    assets[k]=path
assert digest(a.map)==manifest['map']['sha256'], 'Mapa distinto del canónico'
src=a.master.read_text(encoding='utf-8')
WELCOME='Bienvenido a Tierra Mágica'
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
# Margins mirror around the binding in the body. The digital cover is separate.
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
    return ''.join('<font name="Symbols">'+html.escape(c)+'</font>' if c in '→−≥≤☐☑☒' else html.escape(c) for c in s)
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
source_paragraphs={}; chapter_folios={}; thematic_entries=[]; part='I'

def paragraph(v,st=body,prefix=''):
    canonical=inline(v,False)
    expected.append(canonical)
    suffix=''
    if section=='Índice temático' and prefix:
        refs=[]
        for m in re.finditer(r'(?<![A-Z])((?:II|I))\.(\d+)(?:[–-]((?:II|I))\.(\d+))?',canonical):
            pr,start,pr_end,end=m.groups();start=int(start);end=int(end or start)
            assert not pr_end or pr==pr_end
            keys=[(pr,i) for i in range(start,end+1)]
            assert all(k in chapter_folios for k in keys),m.group()
            # Chapter destinations are used as exact, stable consultation
            # folios; no guessing of an individual subtopic's location.
            first=chapter_folios[keys[0]]
            last=chapter_folios[keys[-1]]
            refs.append(str(first) if first==last else f'{first}–{last}')
        if refs:
            suffix=' · Folios de inicio: '+', '.join(refs)+'.'
            thematic_entries.append({'source':canonical,'folios':refs})
    pp=Paragraph(escaped(prefix)+inline(v)+escaped(suffix),st)
    pid=len(source_paragraphs)+1
    source_paragraphs[pid]=prefix+canonical+suffix
    pp._tm_id=pid
    return pp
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
C=canvas.Canvas(str(raw),pagesize=(W,H),pageCompression=1,initialFontName='Body',invariant=1)
C.setTitle('Tierra Mágica — Manual básico'); C.setAuthor('Tierra Mágica')
paper=ImageReader(str(assets['paper']))
page=0; y=TOP; started=False; section='Manual básico'; toc=[]; pictures=[]; page_content=0
regions=[]; table_groups=[]; table_audit=[]; sections=[]; heading_art_checks=[]
# Native resolution is retained. Digital compression is derived from the
# verified original; the map and the two original alpha portraits remain PNG.
encoded={}
def encoded_art(key):
    if key in encoded:return encoded[key]
    path=a.map if key=='map' else assets[key]
    with Image.open(path) as im:
        if im.mode=='RGB' and key!='map' and path.suffix.lower()!='.jpg':
            target=work/('art_%03d.jpg'%len(encoded))
            im.save(target,quality=94,subsampling=0,optimize=True)
        else: target=path
    encoded[key]=target
    return target
def plain_par(p):
    v=p.getPlainText()
    if not v and getattr(p,'blPara',None) is not None:
        bp=p.blPara
        if bp.kind==0:return ' '.join(' '.join(line[1]) for line in bp.lines)
        return ' '.join(''.join(w.text for w in line.words) for line in bp.lines)
    return v
def add_region(kind,txt,rect,**more):
    regions.append({'kind':kind,'page':page,'text':txt,'rect':list(rect),**more})

def general_header():
    # Vector cartouche derived from the general TM astrolabe motif.
    x=W/2; cy=H-42
    C.saveState()
    C.setStrokeColor(GOLD);C.setLineWidth(.55)
    C.line(64,cy,x-48,cy);C.line(x+48,cy,W-64,cy)
    C.setLineWidth(.32)
    C.line(117,cy-3,x-55,cy-3);C.line(x+55,cy-3,W-117,cy-3)
    for side in (-1,1):
        star(x+side*43,cy,3.5)
        flour(x+side*15,cy,.35,side,GOLD)
    C.setFillColor(BLUE);C.setStrokeColor(GOLD);C.setLineWidth(.8)
    C.circle(x,cy,14,stroke=1,fill=1)
    compass(x,cy,10.5,LIGHT)
    star(x,cy,2.3,LIGHT)
    C.restoreState()

def background(num):
    C.drawImage(paper,0,0,W,H);refined_frame(num)
    if num==1 and section==WELCOME:
        general_header()
    else:
        running(section[:94])
def finish():
    global started
    if started:C.showPage();started=False
def start():
    global page,y,started,page_content,LEFT,RIGHT
    if started:finish()
    page+=1; y=TOP;started=True;page_content=0
    LEFT=62 if page%2 else 38;RIGHT=LEFT+WIDTH
    background(page)
def ensure(h):
    global y
    if not started or y-h<BOTTOM:start()
def draw_par(p,x,yy,w):
    _,h=p.wrap(w,10000)
    p.drawOn(C,x,yy-h)
    if C._filename==str(raw):add_region('paragraph',plain_par(p),(x,H-yy,x+w,H-(yy-h)),source_id=p._tm_id)
    return yy-h-p.style.spaceAfter
def draw_wide(p,keep=0,center_page=False):
    global y,page_content
    _,h=p.wrap(WIDTH,10000)
    ensure(h+p.style.spaceAfter+keep)
    y=draw_par(p,(W-WIDTH)/2 if center_page else LEFT,y,WIDTH);page_content+=1
def welcome_paragraph(inl):
    # One reading column on the welcome page; the regular book grid is unchanged.
    global y,page_content
    lead=inl and inl[0]['t']=='Strong'
    st=style('BienvenidaRuta' if lead else 'Bienvenida',11,16.5,spaceAfter=12)
    p=paragraph(inl,st)
    inset=33
    width=WIDTH-2*inset
    _,h=p.wrap(width,10000)
    if y-h-st.spaceAfter<BOTTOM or page!=1:
        raise RuntimeError('La bienvenida debe caber en el folio 1')
    y=draw_par(p,(W-width)/2,y,width)
    page_content+=1
def welcome_landscape():
    global y,page_content
    key='welcome_landscape'; source=assets[key]
    with Image.open(source) as im: iw,ih=im.size
    width=min(472,iw*72/300)
    height=width*ih/iw
    if page!=1 or y-height-16<BOTTOM:
        raise RuntimeError('La viñeta debe caber junto al título de bienvenida')
    # The supplied alpha fades into the real page texture; never frame this art.
    C.drawImage(str(encoded_art(key)),(W-width)/2,y-height,width,height,mask='auto')
    x=(W-width)/2
    pictures.append({'asset':key,'body_page':page,'pixel_dimensions':[iw,ih],
        'display_pt':[round(width,2),round(height,2)],'effective_ppi':round(72*iw/width,1),
        'rect':[round(x,2),round(H-y,2),round(x+width,2),round(H-y+height,2)]})
    y-=height+17
    page_content+=1

def art_size(key,maxwidth,maxheight):
    path=a.map if key=='map' else assets[key]
    with Image.open(path) as im:iw,ih=im.size
    scale=min(maxwidth/iw,maxheight/ih)
    return iw*scale,ih*scale,iw,ih
def place_art(key,x,top,maxwidth,maxheight):
    global page_content
    ww,hh,iw,ih=art_size(key,maxwidth,maxheight)
    xx=x+(maxwidth-ww)/2
    C.drawImage(str(encoded_art(key)),xx,top-hh,ww,hh,mask='auto')
    if not key.endswith(':placa'):
        C.setStrokeColor(GOLD);C.setLineWidth(.6);C.rect(xx,top-hh,ww,hh,stroke=1,fill=0)
    pictures.append({'asset':key,'body_page':page,'pixel_dimensions':[iw,ih],
        'display_pt':[round(ww,2),round(hh,2)],'effective_ppi':round(72*iw/ww,1),
        'rect':[round(xx,2),round(H-top,2),round(xx+ww,2),round(H-top+hh,2)]})
    page_content+=1
    return hh
def art(key,maxheight=340):
    global y
    ww,hh,_,_=art_size(key,WIDTH,maxheight)
    if key.endswith(':placa'):
        ensure(hh+37)
        C.setFont('Bold',10);C.setFillColor(BLUE)
        C.drawCentredString(W/2,y-12,key.split(':')[0]+' — lámina de personaje')
        y-=21
    else:ensure(hh+14)
    y-=place_art(key,LEFT,y,WIDTH,maxheight)+12
def race_opening(label,inl,lvl):
    global y
    portrait=label+':retrato'
    hasportrait=portrait in assets
    maxheight=318 if hasportrait else 356
    maxwidth=(WIDTH-16)/2 if hasportrait else WIDTH
    h=art_size(label,maxwidth,maxheight)[1]
    if hasportrait:h=max(h,art_size(portrait,maxwidth,maxheight)[1])
    pp=paragraph(inl,heads[min(lvl,6)])
    ph=pp.wrap(WIDTH,10000)[1]+pp.style.spaceAfter
    ensure(ph+h+55)
    title_page=page
    draw_wide(pp,h+35)
    if hasportrait:
        h1=place_art(label,LEFT,y,maxwidth,maxheight)
        h2=place_art(portrait,LEFT+maxwidth+16,y,maxwidth,maxheight)
        y-=max(h1,h2)+13
    else:
        y-=place_art(label,LEFT,y,WIDTH,maxheight)+13
    heading_art_checks.append({'heading':label,'heading_page':title_page,'art_page':page,'same_page':title_page==page})
    # Extra anatomical plates can follow narrative on the same race, instead
    # of pushing its introduction onto an otherwise unrelated page.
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
                    for fragment in parts:fragment._tm_id=pp._tm_id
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
    if len(groups)>1:table_groups.append({'table':tablecount,'columns':n,'groups':groups,'headers':texts[0]})
    for group_nr,group in enumerate(groups):
        mins=[minima[k] for k in group]; ws=[weights[k] for k in group]
        if sum(mins)>WIDTH:mins=[m*WIDTH/sum(mins) for m in mins]
        rest=max(0,WIDTH-sum(mins)); widths=[m+rest*w/sum(ws) for m,w in zip(mins,ws)]
        # Recreate paragraphs: ReportLab may mutate cells during splitting.
        selected=[[Paragraph(data[i][k].text,cellstyles[i<len(header)]) for k in group] for i in range(len(data))]
        tbl=Table(selected,colWidths=widths,repeatRows=len(header),splitByRow=1,splitInRow=0,hAlign='LEFT')
        tbl.setStyle(TableStyle([('FONTNAME',(0,0),(-1,-1),'Body'),('BACKGROUND',(0,0),(-1,len(header)-1),BLUE),('ROWBACKGROUNDS',(0,len(header)),(-1,-1),[HexColor('#fff5df'),HexColor('#f0e2c4')]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),('GRID',(0,0),(-1,-1),.35,HexColor('#bda47a'))]))
        if not started:start()
        # Audit the actual laid-out cells in all consecutive complete-row
        # fragments.  No cell is silently split across pages.
        group_rows=[]
        def draw_table(part,x,top,h):
            part.drawOn(C,x,top-h)
            yy=top
            for r,rh in enumerate(part._rowHeights):
                xx=x; vals=[]
                for c,cw in enumerate(part._colWidths):
                    val=part._cellvalues[r][c]
                    objs=list(val) if isinstance(val,(tuple,list)) else [val]
                    txt=' '.join(plain_par(v) if isinstance(v,Paragraph) else str(v) for v in objs)
                    add_region('cell',txt,(xx,H-yy,xx+cw,H-yy+rh),table=tablecount,group=group_nr)
                    vals.append(txt);xx+=cw
                group_rows.append(vals);yy-=rh
        while tbl:
            avail=y-BOTTOM
            h=tbl.wrap(WIDTH,avail)[1]
            if h<=avail:
                draw_table(tbl,LEFT,y,h); y-=h+9;page_content+=1;break
            pieces=tbl.split(WIDTH,avail) if avail>45 else []
            if not pieces:
                if avail>=TOP-BOTTOM-1:raise RuntimeError('Tabla demasiado alta para dividir: '+str(tablecount))
                start();continue
            part=pieces[0];h=part.wrap(WIDTH,avail)[1];draw_table(part,LEFT,y,h);page_content+=1
            if len(pieces)==1: y-=h+9;break
            tbl=pieces[1];start()
        # Match every complete data row, in order, after repeated headers.
        want=[[texts[r][k] for k in group] for r in range(len(texts))]
        def canon(v):return ''.join(unicodedata.normalize('NFC',v).split())
        def row_norm(row):return tuple(canon(v) for v in row)
        wants=[row_norm(r) for r in want]
        got=[row_norm(r) for r in group_rows]
        # A source data row equal to its header is allowed, since matching
        # prefers the next expected row before removing repeated headers.
        k=0; err=[]
        for row in got:
            if k<len(wants) and row==wants[k]:k+=1
            elif row in wants[:len(header)]:continue
            else:err.append(list(row))
        table_audit.append({'table':tablecount,'group':group_nr,'expected_rows':len(wants),'matched_rows':k,'mismatches':err[:3],'passed':k==len(wants) and not err})
# Compose text and each table exactly once in the sequence of the source.
pending=[]; active_race=None; racekeys=set(k for k in assets if k in ['Humanos','Enanos','Élficos','Orcos','Goblinoides','Terios / Anihombres','Feéricos','Ankar','Cristálidos','Verdantes','Micelios','Coralios'])
deities=['Eïra','Khorun','Varkor','Aster','Ilyr','Nereth','Vaelun','Aurea','Nemor','Oria','Vael','Selene']
def flush():
    global pending
    if pending:column_flow(pending);pending=[]
for b in blocks:
    t,c=b['t'],b.get('c')
    if t=='Header':
        lvl,_,inl=c;label=inline(inl,False)
        if active_race and (label in racekeys or lvl<=4):
            flush()
            if active_race+':placa' in assets:art(active_race+':placa',275)
            active_race=None
        if lvl<=2 or label in racekeys:
            flush()
            if lvl<=2:
                if started and page_content and (lvl==1 or (lvl==2 and (re.match(r'^\d+\.',label) or label=='Índice temático'))):
                    if not (section.startswith('PARTE I —') and page_content==1):finish()
                section=label
                if label.startswith('PARTE II'):part='II'
                is_welcome=lvl==1 and label==WELCOME
                heading_style=style('Título de bienvenida',25,32,fontName='Display',
                                    textColor=BLUE,spaceAfter=9,alignment=1) if is_welcome else heads[lvl]
                pp=paragraph(inl,heading_style)
                ensure(pp.wrap(WIDTH,10000)[1]+pp.style.spaceAfter+25)
                if lvl==2 and re.match(r'^\d+\.',label):
                    chapter_folios[(part,int(label.split('.')[0]))]=page
                toc.append((lvl,label,page))
                draw_wide(pp,25,center_page=is_welcome)
                if is_welcome:welcome_landscape()
                if lvl==1 and label.startswith('PARTE II'):art('map',390)
                if lvl==2:
                    for i,name in enumerate(deities,26):
                        if label.startswith(f'{i}. {name}'):art(name,515);break
            else:
                race_opening(label,inl,lvl)
                active_race=label
        else:pending+=list(flow([b]))
    elif t=='Table':flush();table_flow(c)
    elif t=='HorizontalRule':
        flush();ensure(20);divider(LEFT,y-8,WIDTH);y-=20
    elif t=='Para' and section==WELCOME:
        welcome_paragraph(c)
    else:pending+=list(flow([b]))
flush()
if active_race and active_race+':placa' in assets:art(active_race+':placa',275)
finish();C.save()
assert tablecount==sum(1 for b in blocks if b['t']=='Table')
assert Counter(x['heading'] for x in heading_art_checks)==Counter(racekeys)
assert all(x['same_page'] for x in heading_art_checks)
# Generate cover and actual index separately. Body pages have their own printed folio,
# front matter is unnumbered. PDF bookmarks include all chapter and part destinations.
front=work/'front.pdf'
C=canvas.Canvas(str(front),pagesize=(W,H),pageCompression=1,initialFontName='Body',invariant=1)
with Image.open(assets['cover']) as im:iw,ih=im.size
scale=max(W/iw,H/ih);ww,hh=iw*scale,ih*scale
C.setFillColor(BLUE);C.rect(0,0,W,H,stroke=0,fill=1);C.drawImage(str(encoded_art('cover')),(W-ww)/2,(H-hh)/2,ww,hh);C.showPage()
links=[];front_pages=1
LEFT,RIGHT=50,562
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
result.save(a.output,garbage=4,deflate=True,clean=True)
result.close();result=fitz.open(a.output)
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
by_page={}
for r in regions:by_page.setdefault(r['page'],[]).append(r)
region_errors=[]; region_counts=Counter(); region_pass=Counter(); source_actual={}
def norm(s):
    return ''.join(unicodedata.normalize('NFC',s).split())
# Use span-center rectangle membership; prevents adjacent cells sharing
# letters and checks symbols as well as words. Text in the PDF itself, not the
# input paragraphs, is the comparison target.
for pageno,rs in by_page.items():
    pg=result[front_pages+pageno-1]
    spans=[]
    for b in pg.get_text('dict')['blocks']:
        if b['type']!=0:continue
        for li in b['lines']:
            for sp in li['spans']:
                x0,y0,x1,y1=sp['bbox']
                spans.append(((x0+x1)/2,(y0+y1)/2,sp['text']))
    for reg in rs:
        kind=reg['kind'];region_counts[kind]+=1
        x0,y0,x1,y1=reg['rect']
        got=''.join(t for x,y,t in spans if x0<=x<x1 and y0<=y<y1)
        if kind=='paragraph':
            source_actual.setdefault(reg['source_id'],[]).append(got)
        if norm(got)==norm(reg['text']):region_pass[kind]+=1
        else:region_errors.append({'page':pageno,'kind':kind,'table':reg.get('table'),'expected':reg['text'][:250],'actual':got[:250],'rect':reg['rect']})

source_errors=[]
for pid,txt in source_paragraphs.items():
    got=''.join(source_actual.get(pid,[]))
    if norm(txt)!=norm(got):source_errors.append({'id':pid,'expected':txt[:250],'actual':got[:250]})
report={'source_sha256':digest(a.master),'pdf_sha256':digest(a.output),'pages':len(result),'front_pages':front_pages,'body_pages':len(bodydoc),'tables':tablecount,'data_rows':datarows,'cells':cells,'main_chapters':sum(1 for lvl,lbl,d in toc if lvl==2 and re.match(r'^\d+\.',lbl)),'illustrations':pictures,'outline_entries':len(toc),'expected_words':sum(expected_tokens.values()),'missing_word_occurrences':sum(missing.values()),'missing_words':missing.most_common(60),'replacement_characters':replacement,'out_of_page_spans':outbounds[:100],'out_of_page_span_count':len(outbounds),'pdf_bytes':a.output.stat().st_size,
    'table_groups':table_groups,'table_row_group_audit_count':len(table_audit),
    'table_row_group_audit_passed':sum(t['passed'] for t in table_audit),
    'table_row_group_audit_failures':[t for t in table_audit if not t['passed']],
    'region_counts':dict(region_counts),'region_passed':dict(region_pass),
    'region_error_count':len(region_errors),'region_errors':region_errors[:90],
    'heading_art_checks':heading_art_checks,'theme_index_entries':thematic_entries,
    'source_paragraph_count':len(source_paragraphs),'source_paragraph_passed':len(source_paragraphs)-len(source_errors),
    'source_paragraph_error_count':len(source_errors),'source_paragraph_errors':source_errors[:90],
    'cover_effective_ppi':round(72*iw/ww,1)}
a.output.with_suffix('.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k not in ['illustrations','missing_words','out_of_page_spans','table_groups','table_row_group_audit_failures','region_errors','heading_art_checks','theme_index_entries','source_paragraph_errors']},ensure_ascii=False))
