#!/usr/bin/env python3
"""Verificación estructural y panorámica RJ-110. No sustituye la inspección de preprensa."""
import fitz,re,json,hashlib,collections,zipfile,sys
from pathlib import Path
from docx import Document
from docx.oxml.ns import qn
from PIL import Image,ImageDraw
base=Path('rj108/output'); target=Path('rj110/output'); visual=Path('rj110/visual')
a=Document(base/'Tierra_Magica_RJ108.docx');b=Document(target/'Tierra_Magica_RJ110.docx')
def content(d):
 out=[];started=False
 for e in d.element.body:
  if e.tag==qn('w:p'):
   sty=e.find('./'+qn('w:pPr')+'/'+qn('w:pStyle'))
   if sty is not None and sty.get(qn('w:val'))=='Heading1':started=True
  if not started or e.tag not in (qn('w:p'),qn('w:tbl')):continue
  ts=tuple((t.text or '') for t in e.iter(qn('w:t')))
  if not ts and not e.xpath('.//w:drawing') and e.tag==qn('w:p') and e.xpath('./w:pPr/w:sectPr'):continue
  out.append((e.tag,ts,tuple(x.get(qn('r:embed')) for x in e.xpath('.//a:blip'))))
 return out
assert content(a)==content(b), 'cuerpo textual/orden/relaciones no idénticos'
assert len(a.tables)==len(b.tables)==306
assert len(a.inline_shapes)==len(b.inline_shapes)==13
def images(p):
 with zipfile.ZipFile(p) as z:return sorted(hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('word/media/'))
assert images(base/'Tierra_Magica_RJ108.docx')==images(target/'Tierra_Magica_RJ110.docx')
pdf=fitz.open(target/'Tierra_Magica_RJ110.pdf'); prev=fitz.open(base/'Tierra_Magica_RJ108.pdf')
toc=pdf.get_toc(); idx=json.load(open('rj110/indice.json'))
runs=[r.text for p in b.paragraphs[:70] for r in p.runs if re.fullmatch(r'\t\d+',r.text)]
assert len(runs)==len(idx)==59
for r,(title,name,style) in zip(runs,idx):
 matches=[x for x in toc if x[1]==title];assert len(matches)==1 and int(r[1:])==matches[0][2], (title,r,matches)
links=[l for p in pdf[:3] for l in p.get_links() if l['kind']==fitz.LINK_GOTO]
assert len(links)==59 and all(0<=l['page']<len(pdf) for l in links)
# PDF sanity checks + comparative extracted text coverage.
def metrics(doc):
 sparse=[];outside=[];bad=[];counts=[];texts=[];overlap=[]
 for i,p in enumerate(doc):
  txt=p.get_text();texts.append(txt)
  if any(c in txt for c in ('\x00','\ufffe','\ufffd')):bad.append(i+1)
  blocks=[x for x in p.get_text('blocks') if x[6]==0]
  for x in blocks:
   if x[0]<-1 or x[1]<-1 or x[2]>p.rect.width+1 or x[3]>p.rect.height+1:outside.append((i+1,x[:4]))
  body=[x for x in blocks if 39<x[1]<p.rect.height-41]
  if i>1 and sum(len(x[4].strip()) for x in body)<100 and not p.get_images():sparse.append((i+1,sum(len(x[4]) for x in body)))
  counts.append(len(txt.strip()))
 return dict(pages=len(doc),sparse=sparse,outside=outside,bad=bad,chars=sum(counts)),texts
new,txt=metrics(pdf);old,oldtxt=metrics(prev)
assert not new['outside'] and not new['bad'],new
def tok(ts):
 words=collections.Counter()
 for v in ts[2:]:
  v=re.sub(r'TIERRA MÁGICA\s*\|\s*(REVISIÓN DEL AUTOR|MANUAL BÁSICO)','',v)
  v=re.sub(r'RJ-\d+\s*·\s*\d+','',v)
  words.update(re.findall(r'[\w]+',v.casefold()))
 return words
newt,oldt=tok(txt),tok(oldtxt)
deficit=oldt-newt
print('Token deficit (repeated headings/table headers and line wrapping explain some):',sum(deficit.values()),'top:',deficit.most_common(20))
print('XML identical, media bytes identical, 306 tables, 13 images, 59 index links, bookmarks:',len(toc))
print('new',new,'old',old)
for p in target.iterdir():print(p.name,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
# All pages rendered at panorama scale, enlarged samples including all main headings/art pages plus sparse pages.
selected={1,2,3,4,5,20,50,80,100,150,200,250,300,350,400,len(pdf)}
selected.update(x[2] for x in toc if x[0]<=2)
selected.update(i+1 for i,p in enumerate(pdf) if p.get_images())
selected.update(i for i,_ in new['sparse'])
for i in range(0,len(pdf),48):
 panel=Image.new('RGB',(8*145,6*202),'#d4dce0');draw=ImageDraw.Draw(panel)
 for j in range(i,min(i+48,len(pdf))):
  p=pdf[j];pix=p.get_pixmap(matrix=fitz.Matrix(.19,.19),alpha=False)
  im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples)
  x=(j-i)%8*145;y=(j-i)//8*202;panel.paste(im,(x+(145-im.width)//2,y+4));draw.text((x+5,y+180),str(j+1),fill='black')
  if j+1 in selected:p.get_pixmap(matrix=fitz.Matrix(1.25,1.25),alpha=False).save(visual/f'page_{j+1:03}.png')
 panel.save(visual/f'panel_{i//48+1:02}.jpg',quality=86)
print('sample enlarged',len(selected))
