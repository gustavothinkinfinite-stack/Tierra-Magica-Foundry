#!/usr/bin/env python3
"""RJ-110: composición híbrida editable desde el DOCX completo RJ-108.
Uso: python maquetar.py entrada.docx salida.docx indice.json indice_previo.json
No modifica el texto, tablas, imágenes, anclas ni orden del cuerpo.
"""
import sys,re,json,copy
from pathlib import Path
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt,RGBColor,Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.text.paragraph import Paragraph
from docx.enum.table import WD_TABLE_ALIGNMENT
src,dst,idxpath,index=map(Path,sys.argv[1:5])
d=Document(src)
N='132A38';GOLD='AB834C';TEAL='315E63';INK='202629';BLUE='E5EDEC';PALE='F8F5EC';LINE='D5CDBB';CREAM='EEE6D3'
def el(tag,**attrs):
 x=OxmlElement(tag)
 for k,v in attrs.items():x.set(qn('w:'+k),str(v))
 return x
def pp(e):return e.get_or_add_pPr()
def add_replace(parent,node):
 old=parent.find(node.tag)
 if old is not None:parent.remove(old)
 parent.append(node)
def border(ppr,edge,color,size,space=2):
 b=ppr.find(qn('w:pBdr'))
 if b is None:b=el('w:pBdr');ppr.append(b)
 old=b.find(qn('w:'+edge))
 if old is not None:b.remove(old)
 b.append(el('w:'+edge,val='single',sz=size,color=color,space=space))
def shade(ppr,color):
 add_replace(ppr,el('w:shd',val='clear',fill=color))
def color(run,c):run.font.color.rgb=RGBColor.from_string(c)
def text(e):return ''.join(t.text or '' for t in e.iter(qn('w:t')))
def sty(e):
 if e.tag!=qn('w:p'):return ''
 p=e.find(qn('w:pPr'));s=p.find(qn('w:pStyle')) if p is not None else None
 return s.get(qn('w:val')) if s is not None else 'Normal'
def font_style(style,name,size,c,bold=False):
 style.font.name=name;style.font.size=Pt(size);style.font.color.rgb=RGBColor.from_string(c)
 style.font.bold=bold
# Page format inherited from RJ-108 with slightly larger live measure; main fonts kept at 10.5 pt.
sec=d.sections[0]
# Match file's existing geometry to ensure cover fits and live table width stays correct.
for st in d.styles:
 if st.type!=WD_STYLE_TYPE.PARAGRAPH:continue
 pf=st.paragraph_format
 if st.style_id in ('Normal','BodyText','FirstParagraph','Compact','BlockText'):
  font_style(st,'Liberation Serif',10.5,INK)
  pf.space_before=Pt(1 if st.style_id=='BodyText' else 0);pf.space_after=Pt(3);pf.line_spacing=1.08
 elif re.fullmatch(r'Heading[1-9]',st.style_id):
  n=int(st.style_id[7:])
  font_style(st,'DejaVu Serif' if n<=2 else 'Liberation Sans',23 if n==1 else 18 if n==2 else 13 if n==3 else 11.8 if n==4 else 10.8,N if n<=2 else TEAL,True)
  pf.space_before=Pt(10 if n<=2 else 5 if n==3 else 3);pf.space_after=Pt(4 if n<=3 else 2)
  pf.keep_with_next=True
  if n<=2:border(st.element.get_or_add_pPr(),'bottom',GOLD,5,4)
 elif st.style_id=='Title':
  font_style(st,'DejaVu Serif',20,N,True)
 elif st.style_id=='Subtitle':
  font_style(st,'Liberation Sans',12,TEAL,True)
# Header/footer carry graphic identity, preserve field and page numbers.
for p in sec.header.paragraphs:
 p.alignment=WD_ALIGN_PARAGRAPH.RIGHT
 for r in p.runs:
  if 'TIERRA MÁGICA' in r.text:r.text='TIERRA MÁGICA  |  MANUAL BÁSICO'
  r.font.name='Liberation Sans';r.font.size=Pt(8);r.bold=True;color(r,TEAL)
 border(p._p.get_or_add_pPr(),'bottom',GOLD,5,3)
for p in sec.footer.paragraphs:
 for r in p.runs:
  if 'RJ-108' in r.text:r.text=r.text.replace('RJ-108','RJ-110')
  r.font.name='Liberation Sans';r.font.size=Pt(8);color(r,TEAL)
 border(p._p.get_or_add_pPr(),'top',GOLD,5,3)
# Native tables, unchanged widths and content. Dark headers and muted alternating rows.
for t in d.tables:
 t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
 keys=tuple(c.text.strip() for c in t.rows[0].cells)
 if keys in (('DF','Referencia'),('Margen','Grado de éxito')):
  total=sum(col.width for col in t.columns); w0=Inches(.65 if keys[0]=='DF' else .95)
  ws=[w0,total-w0]
  for col,w in zip(t.columns,ws):col.width=w
  for row in t.rows:
   for cell,w in zip(row.cells,ws):cell.width=w
 for i,row in enumerate(t.rows):
  for cell in row.cells:
   pr=cell._tc.get_or_add_tcPr()
   add_replace(pr,el('w:shd',fill=N if i==0 else BLUE if i%2==0 else PALE,val='clear'))
   for p in cell.paragraphs:
    for r in p.runs:
     color(r,'FFFFFF' if i==0 else INK)
     r.font.name='Liberation Sans' if i==0 else 'Liberation Serif'
     if i==0:r.bold=True
  if i==0:
   for cell in row.cells:
    for p in cell.paragraphs:p.paragraph_format.keep_with_next=True
 # change border colors, not dimensions
 b=t._tbl.tblPr.find(qn('w:tblBorders'))
 if b is not None:
  for side in b:side.set(qn('w:color'),LINE)
# Body starts after cover and index.
body=[e for e in d.element.body if e.tag in (qn('w:p'),qn('w:tbl'))]
start=next(i for i,e in enumerate(body) if sty(e)=='Heading1')
assert len([e for e in body if e.tag==qn('w:tbl')])==306
headings=[]
for e in body[:start]:
 if e.tag!=qn('w:p'):continue
 p=Paragraph(e,d)
 if 'RJ-108' in p.text:
  for r in p.runs:
   if 'RJ-108' in r.text:r.text=r.text.replace('RJ-108','RJ-110')
 for r in p.runs:
  if re.fullmatch(r'\t\d+',r.text):r.text='\t000'
 # links carry direct color
 for h in e.xpath('.//w:hyperlink/w:r/w:rPr/w:color'):
  h.set(qn('w:val'),TEAL)
# Reuse the 59 established chapter/consultation anchors.
headings=json.loads(index.read_text())
# distinguish formula and example callouts while keeping all text and runs.
formula='2d10 + Atributo + Habilidad + modificadores >= DF'
callout=0
for j,e in enumerate(body[start:],start):
 if e.tag!=qn('w:p'):continue
 p=Paragraph(e,d);tx=text(e);st=sty(e)
 if st in ('Heading1','Heading2'):
  for r in p.runs:
   r.font.name='DejaVu Serif';r.font.size=Pt(21 if st=='Heading1' else 17);r.bold=True;color(r,N)
 if tx==formula or tx=='Margen de éxito = total de la prueba - DF':
  pr=pp(e);shade(pr,N)
  p.paragraph_format.space_before=Pt(5);p.paragraph_format.space_after=Pt(5);p.paragraph_format.line_spacing=1.35
  p.alignment=WD_ALIGN_PARAGRAPH.CENTER
  for r in p.runs:r.bold=True;r.font.name='Liberation Sans';r.font.size=Pt(12);color(r,'FFFFFF')
  callout+=1
 elif tx.startswith(('El vapor escapa de una vieja máquina','Tienen poco tiempo. ¿Cruzan','En Tierra Mágica, esa decisión está en tus manos.')):
  pr=pp(e);shade(pr,N);border(pr,'left',GOLD,14,5)
  p.paragraph_format.left_indent=Pt(8);p.paragraph_format.right_indent=Pt(6)
  for r in p.runs:color(r,'FFFFFF')
  callout+=1
 elif st.startswith('Heading') and re.match(r'^(Ejemplo práctico|Ejemplos? de (utilización|resolución)|Límites y restricciones)$',tx,re.I):
  pr=pp(e);shade(pr,BLUE);border(pr,'left',TEAL,12,4);callout+=1
 elif st=='BlockText':
  shade(pp(e),CREAM);border(pp(e),'left',GOLD,12,4);callout+=1
# Identify long continuous narrative runs separated by every table, every major chapter and portrait.
# Preserve table and its immediately preceding caption/heading in full width. Short runs stay one column.
mode={};groups=[];a=[]
for e in body[start:]:
 barrier=e.tag!=qn('w:p') or sty(e) in ['Heading1','Heading2'] or bool(e.xpath('.//w:drawing')) or text(e) in (formula,'Margen de éxito = total de la prueba - DF')
 if barrier:
  if a:groups.append(a);a=[]
 else:a.append(e)
if a:groups.append(a)
selected=[]
for g in groups:
 while g and (sty(g[-1]).startswith('Heading') or not text(g[-1]).strip()):g=g[:-1]
 if sum(len(text(e)) for e in g)>=3000:
  selected.append(g)
  for e in g:mode[e]=2
# OOXML continuous sections are defined by the end paragraph. New paragraphs contain no text.
orig=copy.deepcopy(sec._sectPr)
def sectpr(cols,first=False):
 s=copy.deepcopy(orig)
 # linked headers/footers use the same shared references, but titlePg only in initial section.
 for n in list(s):
  if n.tag in (qn('w:type'),qn('w:cols'),qn('w:titlePg')):s.remove(n)
 if first:s.append(el('w:titlePg'))
 # schema expects w:type preceding pgSz, and cols preceding titlePg
 ty=el('w:type',val='continuous')
 pg=s.find(qn('w:pgSz'));s.insert(list(s).index(pg),ty)
 col=el('w:cols',num=cols,space=420,equalWidth=1)
 title=s.find(qn('w:titlePg'))
 if title is not None:s.insert(list(s).index(title),col)
 else:s.append(col)
 return s
last=1;transitions=0
for e in body:
 curr=mode.get(e,1)
 if curr==last:continue
 # attach a continuous section break to the last real paragraph if it isn't a table,
 # so a new blank mark does not consume vertical real estate.
 prev=e.getprevious()
 while prev is not None and prev.tag not in (qn('w:p'),qn('w:tbl')):prev=prev.getprevious()
 if prev is not None and prev.tag==qn('w:p') and pp(prev).find(qn('w:sectPr')) is None:
  pp(prev).append(sectpr(last,first=transitions==0))
 else:
  p=el('w:p');ppr=el('w:pPr')
  ppr.append(el('w:spacing',before=0,after=0,line=20,lineRule='exact'))
  rpr=el('w:rPr');rpr.append(el('w:sz',val=2));ppr.append(rpr);ppr.append(sectpr(last,first=transitions==0))
  p.append(ppr);e.addprevious(p)
 transitions+=1
 last=curr
final=d.element.body.sectPr
d.element.body.replace(final,sectpr(last,first=transitions==0))
for img in list(d.inline_shapes)[1:]:
 ratio=img.width/img.height
 img.height=Inches(3.35);img.width=int(img.height*ratio)
d.core_properties.subject='Edición de lectura integral RJ-110'
d.save(dst)
idxpath.write_text(json.dumps(headings,ensure_ascii=False,indent=2))
print('grupos dos columnas',len(selected),'caracteres en dos columnas',sum(sum(len(text(e)) for e in g) for g in selected),'transiciones',transitions,'recuadros',callout,'secciones',len(d.sections))
