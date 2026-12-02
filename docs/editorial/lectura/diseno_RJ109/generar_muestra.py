#!/usr/bin/env python3
"""Muestra editorial RJ-109: texto real de la proyección RJ-108, arte original recuperado.
Uso: python generar_muestra.py LECTURA.md DIRECTORIO_ARTE salida.pdf
Dependencias: reportlab, Pillow; Liberation Serif/Sans y DejaVu Serif.
"""
from pathlib import Path
import sys,re,html,hashlib,math
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, Color
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph,Table,TableStyle
from reportlab.lib.utils import ImageReader
from PIL import Image
SRC,ART,OUT=map(Path,sys.argv[1:4])
s=SRC.read_text(encoding='utf8')
for name,f in [('Text','LiberationSerif-Regular'),('TextB','LiberationSerif-Bold'),('TextI','LiberationSerif-Italic'),('TextBI','LiberationSerif-BoldItalic'),('Sans','LiberationSans-Regular'),('SansB','LiberationSans-Bold')]:
 pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/liberation/'+f+'.ttf'))
pdfmetrics.registerFontFamily('Text',normal='Text',bold='TextB',italic='TextI',boldItalic='TextBI')
pdfmetrics.registerFontFamily('Sans',normal='Sans',bold='SansB',italic='Sans',boldItalic='SansB')
pdfmetrics.registerFont(TTFont('Display','/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'))
pdfmetrics.registerFont(TTFont('DisplayB','/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'))
W,H=letter
N=HexColor('#132A38'); TEAL=HexColor('#315E63'); GOLD=HexColor('#AB834C'); PALE=HexColor('#F8F5EC'); PAPER=HexColor('#FFFDF7'); INK=HexColor('#202629'); MUTED=HexColor('#5F6260'); LINE=HexColor('#D5CDBB'); CREAM=HexColor('#EEE6D3'); BLUE=HexColor('#E5EDEC'); WHITE=HexColor('#FFFFFF')
M=43; GAP=21; CW=(W-2*M-GAP)/2
c=canvas.Canvas(str(OUT),pagesize=letter,pageCompression=1)
c.setTitle('Tierra Mágica — Muestra editorial RJ-109')
c.setAuthor('Tierra Mágica')
page=0; checks=[]; expected=[]
def yy(t):return H-t
def rect(x,t,w,h,fill=None,stroke=None,r=0):
 c.setFillColor(fill or WHITE); c.setStrokeColor(stroke or fill or WHITE); c.setLineWidth(.65)
 if r:c.roundRect(x,yy(t+h),w,h,r,fill=int(fill is not None),stroke=int(stroke is not None))
 else:c.rect(x,yy(t+h),w,h,fill=int(fill is not None),stroke=int(stroke is not None))
def line(x1,t1,x2,t2,color=LINE,width=.7):
 c.setStrokeColor(color);c.setLineWidth(width);c.line(x1,yy(t1),x2,yy(t2))
def tx(x,t,v,font='Sans',size=9,color=INK,align='left'):
 c.setFillColor(color);c.setFont(font,size)
 f={'left':c.drawString,'right':c.drawRightString,'center':c.drawCentredString}[align];f(x,yy(t+size),v)
def diamond(x,t,r=3,color=GOLD):
 p=c.beginPath();p.moveTo(x,yy(t-r));p.lineTo(x+r,yy(t));p.lineTo(x,yy(t+r));p.lineTo(x-r,yy(t));p.close();c.setFillColor(color);c.drawPath(p,fill=1,stroke=0)
def ornament(x,t,w,color=GOLD):
 line(x,t,x+w/2-9,t,color);diamond(x+w/2,t,3,color);line(x+w/2+9,t,x+w,t,color)
def mark(x,t,r=26,color=GOLD):
 c.setStrokeColor(color);c.setLineWidth(.6)
 for k in (1,.72):c.circle(x,yy(t),r*k,stroke=1,fill=0)
 for i in range(12):
  a=i*math.pi/6;line(x+math.cos(a)*r*.78,t+math.sin(a)*r*.78,x+math.cos(a)*r,t+math.sin(a)*r,color,.55)
 for a in (0,math.pi/2):
  line(x-math.cos(a)*r*.62,t-math.sin(a)*r*.62,x+math.cos(a)*r*.62,t+math.sin(a)*r*.62,color,.5)
 diamond(x,t,3,color)
def plain(v):
 return re.sub(r'\*\*|(?<!\*)\*(?!\*)','',v)
def markup(v):
 v=html.escape(v,quote=False)
 v=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',v)
 v=re.sub(r'(?<!\*)\*(.+?)\*(?!\*)',r'<i>\1</i>',v)
 return v
def para(v,x,t,w,sz=11,lead=13.7,color=INK,font='Text',space=7,align=0):
 p=Paragraph(markup(v),ParagraphStyle('p',fontName=font,fontSize=sz,leading=lead,textColor=color,alignment=align,allowWidows=0,allowOrphans=0,splitLongWords=0))
 _,h=p.wrap(w,10000);p.drawOn(c,x,yy(t+h)); checks.append((page,t+h,plain(v)[:65]));expected.append((page,plain(v)));return t+h+space
def heading(v,x,t,w,sz=13,color=TEAL):
 return para(v,x,t,w,sz=sz,lead=sz+2,font='SansB',color=color,space=5)
def paras(a,x,t,w,**kw):
 for v in a:t=para(v,x,t,w,**kw)
 return t
def excerpt(start,end,source=s):
 a=source.index(start)+len(start);b=source.index(end,a);return source[a:b].strip()
def blocks(v):return [p.strip() for p in v.split('\n\n') if p.strip()]
def section(start,end,source=s):return blocks(excerpt(start,end,source))
def pagebase(sectionname,unit):
 global page
 page+=1
 rect(0,0,W,H,PAPER)
 rect(0,0,W,8,N);rect(0,8,W,2,GOLD)
 tx(M,20,'TIERRA MÁGICA',font='SansB',size=9,color=N)
 tx(W-M,20,sectionname.upper(),font='SansB',size=8.3,color=TEAL,align='right')
 line(M,38,W-M,38,GOLD,.7)
 line(M,H-39,W-M,H-39,GOLD,.7)
 tx(M,H-29,'MUESTRA EDITORIAL  /  RJ-109',size=7.5,color=MUTED)
 tx(W/2,H-30,unit,font='SansB',size=8,color=N,align='center')
 tx(W-M,H-31,f'{page:02}',font='SansB',size=10,color=N,align='right')
 return 53
def title(kicker,title,t=53,sub=None,sz=29):
 tx(M,t,kicker,font='SansB',size=9.1,color=TEAL)
 t=para(title,M,t+16,W-2*M,sz=sz,lead=sz+5,font='DisplayB',color=N,space=4)
 if sub:t=para(sub,M,t,W-2*M,sz=12,lead=14,font='TextI',color=MUTED,space=6)
 ornament(M,t+3,W-2*M);return t+17
def panel(v,x,t,w,label,fill=BLUE,sz=10.5):
 p=Paragraph(markup(v),ParagraphStyle('box',fontName='Text',fontSize=sz,leading=sz+3,textColor=INK))
 _,h=p.wrap(w-24,10000); h+=33; checks.append((page,t+h,'panel '+label))
 rect(x,t,w,h,fill,LINE,r=3);rect(x,t,3,h,TEAL)
 tx(x+12,t+8,label,font='SansB',size=8.6,color=TEAL); 
 para(v,x+12,t+21,w-24,sz=sz,lead=sz+3,space=0);return t+h+10
def table(rows,widths,x,t,sz=10.0):
 cells=[]
 for i,row in enumerate(rows):
  cells.append([Paragraph(markup(z),ParagraphStyle('cell',fontName='SansB' if i==0 else 'Text',fontSize=sz if i else 9.5,leading=sz+2,textColor=WHITE if i==0 else INK)) for z in row])
 tb=Table(cells,colWidths=widths,repeatRows=1,hAlign='LEFT')
 tb.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),N),('ROWBACKGROUNDS',(0,1),(-1,-1),[PALE,BLUE]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('LINEBELOW',(0,0),(-1,0),1.1,GOLD),('LINEBELOW',(0,1),(-1,-1),.4,LINE)]))
 _,h=tb.wrap(sum(widths),10000);tb.drawOn(c,x,yy(t+h)); checks.append((page,t+h,'table'));expected.extend((page,z) for r in rows for z in r);return t+h+9
def imagefit(path,x,t,w,h):
 im=Image.open(path);a,b=im.size;ratio=min(w/a,h/b);dw,dh=a*ratio,b*ratio
 c.drawImage(str(path),x+(w-dw)/2,yy(t+(h-dh)/2+dh),dw,dh,mask='auto')
def mdtable(start,end,source=s):
 a=excerpt(start,end,source);return [[v.strip() for v in l.strip().strip('|').split('|')] for l in a.splitlines() if l.startswith('|') and not re.match(r'^\|\s*:?-',l)]
def end():
 c.showPage()
# 1 cover: reuse original artwork without cropping or restructuring.
page+=1
rect(0,0,W,H,N);rect(16,16,W-32,H-32,None,GOLD)
imagefit(ART/'image1.jpg',32,29,W-64,704)
line(32,743,W-32,743,GOLD,.9)
tx(W/2,754,'MUESTRA DE COMPOSICIÓN INTERIOR  /  RJ-109',font='SansB',size=11,color=CREAM,align='center');end()
# 2 opening: real I.1, no new text.
pagebase('Parte I  /  Reglas','I.1')
t=title('CAPÍTULO 01','Qué es Tierra Mágica',sz=31)
openb=section('### Una aventura por comenzar\n','### ¿Qué es un juego de rol?')
# dark literary opening panel, exact first 3 paragraphs
rect(M,t,W-2*M,149,N);rect(M+1,t+1,4,147,GOLD);mark(W-M-35,t+32,23,GOLD)
z=t+17
for v in openb[:3]:z=para(v,M+17,z,W-2*M-100,sz=12,lead=15.2,color=WHITE,space=6)
assert z<t+149
t=t+162;t=para(openb[3],M,t,W-2*M,sz=11.8,lead=15,space=10)
a=t;b=t
a=heading('¿Qué es un juego de rol?',M,a,CW)
a=paras(section('### ¿Qué es un juego de rol?\n','### Tu personaje, tu camino'),M,a,CW,sz=11,lead=13.6,space=6)
b=heading('Tu personaje, tu camino',M+CW+GAP,b,CW)
b=paras(section('### Tu personaje, tu camino\n','### Principios del juego'),M+CW+GAP,b,CW,sz=11,lead=13.6,space=6)
t=max(a,b)+8
heading('Principios del juego',M,t,W-2*M)
# excerpt, first four principles
lines=excerpt('### Principios del juego\n','## 2. Regla fundamental').splitlines()[:4]
t+=25
for i,v in enumerate(lines):
 x=M+(i%2)*(CW+GAP);y=t+(i//2)*42
 diamond(x+3,y+7,2.5,TEAL);para(v[2:],x+12,y,CW-12,sz=10.1,lead=12.3,space=0)
end()
# 3 core rules, formula, example and table
pagebase('Parte I  /  Reglas','I.2')
t=title('CAPÍTULO 02','Regla fundamental')
formula='2d10 + Atributo + Habilidad + modificadores >= DF'
assert formula in s
rect(M,t,W-2*M,54,N)
tx(M+13,t+7,'RESOLUCIÓN DE UNA PRUEBA',font='SansB',size=9,color=CREAM)
para('**'+formula+'**',M+13,t+23,W-2*M-26,sz=15,lead=18,color=WHITE,space=0,align=1)
t+=66; a=b=t
rr=section('### Los dados y las pruebas\n','### Ejemplo práctico')
a=heading('Los dados y las pruebas',M,a,CW)
a=paras(rr[:3]+rr[4:],M,a,CW,sz=11,lead=13.6,space=7)
ex=section('### Ejemplo práctico\n','### Dificultades')
a=panel(ex[0],M,a,CW,'EJEMPLO PRÁCTICO')
a=paras(ex[1:],M,a,CW,sz=10.7,lead=13.3)
x=M+CW+GAP
b=heading('Dificultades',x,b,CW)
rows=mdtable('### Dificultades\n','### Ventaja y Desventaja')
b=table(rows,[43,CW-43],x,b,sz=10.2)
b=heading('Ventaja y Desventaja',x,b,CW)
v=section('### Ventaja y Desventaja\n','### Hazañas y Pifias')
b=para(v[0],x,b,CW,sz=10.6,lead=13)
for k in v[1].splitlines(): b=para(k[2:],x,b,CW,sz=10.6,lead=13,space=3)
b=paras(v[2:],x,b,CW,sz=10.6,lead=13,space=5)
end()
# 4 ascendencia: complete static racial characteristics and restrictions
pagebase('Parte I  /  Creación de personaje','I.3')
t=title('ASCENDENCIA','Coralios',sub='Pueblos de los Arrecifes Vivos')
v=excerpt('##### Coralios\n','#### Notas de balance y progresión racial')
quote=blocks(v)[1]
t=para(quote,M,t,W-2*M,sz=12.2,lead=15,font='TextI',color=TEAL,space=11)
# exact mechanical stats displayed as compact cards
stats=excerpt('###### Características raciales\n','###### Respiración, hidratación y protección',v).splitlines()
for i,z in enumerate(stats[:3]):
 x=M+i*(W-2*M+12)/3; w=(W-2*M-24)/3
 label,value=plain(z[2:]).split(': ',1)
 rect(x,t,w,55,BLUE,LINE,3);tx(x+10,t+8,label.upper(),font='SansB',size=8,color=TEAL)
 tx(x+10,t+20,value.rstrip('.'),font='DisplayB',size=21,color=N)
t+=66;a=b=t;x=M+CW+GAP
a=heading('Características raciales',M,a,CW)
for z in stats[3:]:a=para(z[2:],M,a,CW,sz=10.9,lead=13.4,space=6)
a=heading('Respiración, hidratación y protección',M,a,CW,sz=12)
a=paras(section('###### Respiración, hidratación y protección\n','###### Movimiento y Sentido de Corriente',v)[::2],M,a,CW,sz=10.7,lead=13.2,space=6)
b=heading('Movimiento y Sentido de Corriente',x,b,CW,sz=12)
b=paras(section('###### Movimiento y Sentido de Corriente\n','###### Ejemplos de utilización',v),x,b,CW,sz=10.7,lead=13.2,space=6)
b=heading('Ejemplos de utilización',x,b,CW,sz=12)
for z in excerpt('###### Ejemplos de utilización\n','###### Límites y restricciones',v).splitlines()[:2]: b=para(z[2:],x,b,CW,sz=10.7,lead=13.2,space=6)
t=max(a,b)+4
limits=blocks(v[v.index('###### Límites y restricciones\n')+len('###### Límites y restricciones\n'):])
t=panel(limits[0],M,t,W-2*M,'LÍMITES Y RESTRICCIONES')
end()
# 5 lore: entire event, split into two columns and campaign callout
pagebase('Parte II  /  Canon del mundo','II.2')
t=title('HISTORIA DE TIERRA MÁGICA','La Vigilia de las Aguas Turbias',sub='Los Cuadernos de Dos Orillas',sz=25)
v=excerpt('### La Vigilia de las Aguas Turbias y los Cuadernos de Dos Orillas\n','### Las Cartas de Hogar')
a0=section('\n','#### Una herencia disputada', '\n'+v)
# ornamental evidence timeline label, not a new date or factual assertion
rect(M,t,W-2*M,32,BLUE,LINE,3)
tx(M+11,t+9,'RECOMPOSICIÓN POSTERIOR A LA FRACTURA',font='SansB',size=9,color=TEAL)
tx(W-M-11,t+9,'FECHA IMPRECISA',font='SansB',size=9,color=TEAL,align='right')
t+=43
a=paras(a0,M,t,CW,sz=10.6,lead=12.5,space=6)
x=M+CW+GAP
b=heading('Una herencia disputada',x,t,CW)
b=paras(section('#### Una herencia disputada\n','#### La Vigilia en una campaña',v),x,b,CW,sz=10.6,lead=12.5,space=6)
t=max(a,b)+6
camp=blocks(v[v.index('#### La Vigilia en una campaña\n')+len('#### La Vigilia en una campaña\n'):])
t=panel(camp[0],M,t,W-2*M,'LA VIGILIA EN UNA CAMPAÑA',sz=10.5)
para(camp[1],M,t,W-2*M,sz=10.5,lead=13,color=MUTED,font='TextI')
end()
# 6 divinity, approved portrait with exact opening
pagebase('Parte I  /  Panteón','I.26')
t=title('PRIMORDIAL  /  VIDA','Eïra y la Primera Semilla',sz=27)
eira=excerpt('## 26. Eïra y la Primera Semilla\n','## 27. Khorun y la Primera Forja');v=section('\n','### La Primera Semilla','\n'+eira)
x=M; imw=244; imh=366
rect(x-2,t-2,imw+4,imh+4,None,GOLD)
imagefit(ART/'image2.jpg',x,t,imw,imh)
right=x+imw+17; rw=W-M-right
z=paras(v[:1],right,t,rw,sz=11.2,lead=14.2,space=10)
z=panel(v[1],right,z,rw,'MÁXIMA DE SUS CULTOS',fill=CREAM,sz=11)
z=para(v[2],right,z,rw,sz=11.2,lead=14.2,space=8)
assert z<t+imh+14
t=max(t+imh,z)+17
t=heading('La Primera Semilla',M,t,W-2*M)
v=section('### La Primera Semilla\n','### Doctrina de Eïra',eira)
t=paras(v[:2],M,t,W-2*M,sz=11.3,lead=14.2,space=7)
t=heading('Doctrina de Eïra',M,t,W-2*M)
v=section('### Doctrina de Eïra\n','### Cultos y sacerdocio',eira)
t=para(v[0],M,t,W-2*M,sz=11.2,lead=14)
end()
# 7 stress case: complete Evocación table with all ten canonical rows
pagebase('Parte I  /  Magia','I.12')
t=title('GRIMORIO CANÓNICO','Evocación',sz=30)
v=section('## 12. Grimorio canónico\n','### Evocación')
t=paras(v,M,t,W-2*M,sz=11.3,lead=14,space=7)
r=mdtable('### Evocación\n','### Alteración')
assert len(r)==11 and all(len(k)==4 for k in r)
t=table(r,[102,64,43,W-2*M-209],M,t,sz=10.1)
end()
for p,b,v in checks:
 if b>H-43:raise ValueError(f'overflow page {p}: bottom={b:.1f} {v}')
c.save()
print('Páginas:',page,'bloques:',len(checks),'sha256:',hashlib.sha256(OUT.read_bytes()).hexdigest())
