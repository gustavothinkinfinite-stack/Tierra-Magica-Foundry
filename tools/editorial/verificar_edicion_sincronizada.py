"""Preflight for the digital illustrated edition. No claim of printer certification."""
import argparse, collections, hashlib,json,re, subprocess
from pathlib import Path
import fitz
from PIL import Image,ImageDraw
p=argparse.ArgumentParser()
p.add_argument('pdf',type=Path)
p.add_argument('--preview-dir',type=Path,required=True)
a=p.parse_args()
a.preview_dir.mkdir(parents=True,exist_ok=True)
d=fitz.open(a.pdf); report=json.loads(a.pdf.with_suffix('.json').read_text())
issues=[]; per_page=[]; imgkeys=set(); fonts={}; actual_img_ppi=[]
headlines=[]
count=0
for sheet,start in enumerate(range(0,len(d),72),1):
    contact=Image.new('RGB',(12*132,6*180),'#d9d4c9');ct=ImageDraw.Draw(contact)
    for i in range(start,min(start+72,len(d))):
        pg=d[i];txt=pg.get_text()
        if tuple(pg.rect)!= (0,0,612,792):issues.append({'page':i+1,'issue':'size'})
        if '\ufffd' in txt:issues.append({'page':i+1,'issue':'replacement character'})
        if not txt.strip() and i!=0:issues.append({'page':i+1,'issue':'no text'})
        for f in pg.get_fonts(full=True):fonts[f[0]]=f
        ii=pg.get_image_info(xrefs=True)
        for im in ii:
            imgkeys.add(im['xref'])
            if im.get('bbox') and im['width'] and im['height']:
                x0,y0,x1,y1=im['bbox']
                if x1>x0 and y1>y0:actual_img_ppi.append((i+1,im['xref'],round(min(im['width']*72/(x1-x0),im['height']*72/(y1-y0)),1)))
        pix=pg.get_pixmap(matrix=fitz.Matrix(.4,.4),alpha=False)
        im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples)
        im.thumbnail((126,163))
        x=(i-start)%12*132;y=(i-start)//12*180
        contact.paste(im,(x+3,y+3));ct.text((x+4,y+166),f'{i+1} | {pg.get_label()}',fill='#161616')
        count+=1
        if 'Rasgo del perfil' in txt or ('VR del armazón' in txt and 'Armazón' in txt) or ('DF de Mecanismo' in txt and 'Armazón' in txt):headlines.append(i)
        per_page.append({'page':i+1,'label':pg.get_label(),'text_chars':len(txt),'images':len(ii)})
    contact.save(a.preview_dir/f'contact_{sheet:02}.jpg',quality=93)
# Check explicit destinations and actual page headings.
toc=d.get_toc();links=[l for pg in d for l in pg.get_links() if l['kind']==fitz.LINK_GOTO]
link_targets=[l['page']+1 for l in links]
expected_targets=[row[2] for row in toc]
if sorted(link_targets)!=sorted(expected_targets):issues.append({'issue':'index targets do not equal bookmarks'})
# Check all chapter and appendix heading destinations; text normalization avoids wrap.
for lvl,title,pn in toc:
    norm=lambda x:''.join(x.split())
    if norm(title) not in norm(d[pn-1].get_text()):issues.append({'page':pn,'issue':'heading not on destination','title':title})
font_lines=subprocess.run(['pdffonts',str(a.pdf)],check=True,capture_output=True,text=True).stdout
fonts_embedded=all(re.search(r'\byes\s+yes\s+yes\s+\d+\s+\d+\s*$',line) for line in font_lines.splitlines()[2:] if line.strip())
if not fonts_embedded:issues.append({'issue':'not all PDF fonts embedded with Unicode mapping'})
# Detailed images of headings, tabular pages and map, at actual half-scale or better.
samples=sorted(set([0,1,2,3,4,len(d)-1]+headlines+[max(0,x['body_page']+report['front_pages']-1) for x in report['illustrations'] if x['asset'] in ['Humanos','Enanos','Goblinoides:placa','Terios / Anihombres','Feéricos','Coralios','Eïra','Khorun','map']]))
for i in samples:
    pg=d[i];pix=pg.get_pixmap(matrix=fitz.Matrix(1,1),alpha=False);pix.save(a.preview_dir/f'page_{i+1:03}.png')
out={'pdf_sha256':hashlib.sha256(a.pdf.read_bytes()).hexdigest(),'pages':len(d),'rendered_pages':count,'page_box_pt':[612,792],'blank_interior_pages':sum(not p['text_chars'] for p in per_page[1:]),'embedded_unicode_fonts':fonts_embedded,'font_report':font_lines,'unique_image_objects':len(imgkeys),'index_links':len(links),'bookmarks':len(toc),'detail_pages':[i+1 for i in samples],'preflight_issues':issues,'digital_profile':'RGB, page size Letter, no printer-specified ICC or bleed. The cover is separate digital artwork; no certification PDF/X. No resampling of original images.','print_resolution_selected':{'cover':report['cover_effective_ppi'],'map':next(x['effective_ppi'] for x in report['illustrations'] if x['asset']=='map'),'min_deity':min(x['effective_ppi'] for x in report['illustrations'] if x['asset'] in ['Eïra','Khorun','Varkor','Aster','Ilyr','Nereth','Vaelun','Aurea','Nemor','Oria','Vael','Selene'])}}
a.pdf.with_name(a.pdf.stem+'_preflight.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(out,ensure_ascii=False))
