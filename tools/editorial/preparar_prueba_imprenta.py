#!/usr/bin/env python3
"""Generate a conditional print geometry proof from the verified reading PDF.
No ICC conversion or PDF/X claim: trim and bleed remain a printer decision.
The original source is not modified. Trim content is copied as PDF forms.
"""
import argparse,hashlib,io,json,re,subprocess
from pathlib import Path
import fitz
from PIL import Image
import numpy as np
p=argparse.ArgumentParser(description=__doc__)
for k in ('source','paper','cover','out'):p.add_argument('--'+k,type=Path,required=True)
p.add_argument('--bleed-mm',type=float,default=3)
p.add_argument('--source-sha256',required=True)
p.add_argument('--verify-only',action='store_true',help='Audit the existing proofs instead of recreating them')
a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(a.source)==a.source_sha256,'PDF source not verified'
assert sha(a.paper)=='241ced894bffe2280ea7f1451e9d987e42f0bd294d9a7cf04c1a1ed94751a212','Paper texture not verified'
assert sha(a.cover)=='defb77be1180e55d4194a9046a38506ab8b35d9ee4b326c7f0e1c9c0916cfe27','VIS-01 not verified'
assert 0<a.bleed_mm<=10,'Invalid provisional bleed'
a.out.mkdir(parents=True,exist_ok=True)
d=fitz.open(a.source)
W,H=612,792;b=a.bleed_mm*72/25.4
assert len(d)==553 and all(abs(pg.rect.width-W)<.01 and abs(pg.rect.height-H)<.01 for pg in d)
trim=fitz.Rect(b,b,W+b,H+b)
def bleed_texture(im):
    # Extend border patterns only outside the trim. The PDF page form covers
    # the entire trim, retaining its original vector text and original images.
    arr=np.asarray(im.convert('RGB'))
    bx=round(arr.shape[1]*b/W);by=round(arr.shape[0]*b/H)
    arr=np.pad(arr,((by,by),(bx,bx),(0,0)),mode='reflect')
    stream=io.BytesIO();Image.fromarray(arr).save(stream,format='PNG',optimize=True)
    return stream.getvalue()
with Image.open(a.paper) as im:paper=bleed_texture(im)
# Take the approved front as actually framed in the digital edition. The
# reflected edge is restricted to discarded bleed, no new illustration.
with Image.open(a.cover) as im:
    # Exact extant cover is provided by the source PDF. This render is only
    # an underlay for the outside-TrimBox overflow (not a promoted resolution).
    m=fitz.Matrix(im.width/W,im.height/H)
    pix=d[0].get_pixmap(matrix=m,alpha=False)
    cover=bleed_texture(Image.frombytes('RGB',(pix.width,pix.height),pix.samples))
def build(name,pages,background,interior=False):
    out=fitz.open();xref=0
    for i in pages:
        pg=out.new_page(width=W+2*b,height=H+2*b)
        if not xref:xref=pg.insert_image(pg.rect,stream=background)
        else:pg.insert_image(pg.rect,xref=xref)
        pg.show_pdf_page(trim,d,i,keep_proportion=False,overlay=True)
        pg.set_trimbox(trim);pg.set_bleedbox(pg.rect)
    if interior:
        # The cover is not a leaf of the book block. Folios and destinations
        # are unchanged, but physical page indices decrease by one.
        out.set_toc([[level,title,target-1] for level,title,target in d.get_toc() if target>1])
        out.set_page_labels([{'startpage':0,'style':'r','firstpagenum':1},{'startpage':2,'style':'D','firstpagenum':1}])
        for i in pages:
            for link in d[i].get_links():
                if link['kind']!=fitz.LINK_GOTO or link['page']<1:continue
                fr=fitz.Rect(link['from']);fr+=fitz.Rect(b,b,b,b)
                to=link.get('to',fitz.Point(0,0));to=fitz.Point(to.x+b,to.y+b)
                out[i-1].insert_link({'kind':fitz.LINK_GOTO,'from':fr,'page':link['page']-1,'to':to,'zoom':link.get('zoom',0)})
    out.set_metadata({'title':'Tierra Mágica — Manual básico — prueba de geometría de imprenta','author':'Tierra Mágica','subject':'Prueba provisional; no certificada para tirada comercial, perfil ICC por confirmar'})
    dest=a.out/name;out.save(dest,garbage=4,deflate=True,clean=True);out.close()
    return dest
interior=a.out/'Tierra_Magica_Interior_Prueba_Imprenta_Carta.pdf'
front=a.out/'Tierra_Magica_Frente_Cubierta_Prueba_Imprenta_Carta.pdf'
if not a.verify_only:
    interior=build(interior.name,list(range(1,len(d))),paper,True)
    front=build(front.name,[0],cover)
# Reopen files. Compare trim renders on *every* page with the source and
# text extraction including punctuation, operators, checkboxes and spaces.
# Differences only at raster boundaries are measured, not silently ignored.
def audit(file,src_ids):
    o=fitz.open(file);issues=[];measure=[];min_margin=[999.]*4
    # Independent identity test for all original image streams (decoded pixels,
    # resolution and alpha mask). One extra bleed texture per page is allowed.
    cache={}
    def image_identity(doc,xref):
        key=(id(doc),xref)
        if key not in cache:
            pix=fitz.Pixmap(doc,xref)
            cache[key]=(pix.width,pix.height,pix.n,hashlib.sha256(pix.samples).hexdigest())
        return cache[key]
    def page_images(doc,pageno):
        return sorted((image_identity(doc,x[0]),image_identity(doc,x[1]) if x[1] else None) for x in doc[pageno].get_images(full=True))
    def spans(page):
        return [s for block in page.get_text('dict')['blocks'] if block['type']==0 for line in block['lines'] for s in line['spans']]
    max_geometry=0.;image_exact=0; geometry_exact=0

    assert len(o)==len(src_ids)
    for n,i in enumerate(src_ids):
        pg=o[n];sp=d[i];tb=pg.trimbox;bb=pg.bleedbox;mb=pg.mediabox
        expected=np.array([b,b,W+b,H+b]);actual=np.array(list(tb))
        if np.max(np.abs(actual-expected))>.015:issues.append({'page':n+1,'kind':'trim'})
        if max(abs(bb[j]-mb[j]) for j in range(4))>.015:issues.append({'page':n+1,'kind':'bleed'})
        if pg.get_text()!=sp.get_text():issues.append({'page':n+1,'kind':'text'})
        from collections import Counter
        orig_images=Counter(page_images(d,i));new_images=Counter(page_images(o,n))
        if orig_images-new_images:issues.append({'page':n+1,'kind':'decoded artwork changed'})
        else:image_exact+=1
        old_sp=spans(sp);new_sp=spans(pg)
        if len(old_sp)!=len(new_sp):issues.append({'page':n+1,'kind':'span count'})
        else:
            geom_error=0.;types_ok=True
            for ss,ts in zip(old_sp,new_sp):
                geom_error=max(geom_error,max(abs(y-x-b) for x,y in zip(ss['bbox'],ts['bbox'])))
                if ss['text']!=ts['text'] or ss['font']!=ts['font'] or abs(ss['size']-ts['size'])>.001:types_ok=False
            max_geometry=max(max_geometry,geom_error)
            if geom_error>.015 or not types_ok:issues.append({'page':n+1,'kind':'text geometry change','delta_pt':geom_error})
            else:geometry_exact+=1
        # Measure the full content margins from page spans, excluding
        # running headers and folios to show the interior body safety zone.
        if i:
            for block in sp.get_text('dict')['blocks']:
                if block['type']!=0:continue
                for line in block['lines']:
                    for span in line['spans']:
                        x0,y0,x1,y1=span['bbox']
                        if y0<53 or y1>741:continue
                        vals=(x0,y0,W-x1,H-y1)
                        min_margin=[min(x,y) for x,y in zip(min_margin,vals)]
        # Fresh page handles: render a separately reopened document at its
        # TrimBox, avoiding an already cached full-media display list.
        old=pg.cropbox
        pg.set_cropbox(tb)
        pg=o.reload_page(pg)
        mat=fitz.Matrix(1,1)
        px=pg.get_pixmap(matrix=mat,alpha=False);py=d[i].get_pixmap(matrix=mat,alpha=False)
        if (px.width,px.height)!=(py.width,py.height):issues.append({'page':n+1,'kind':'raster dimensions'})
        else:
            x=np.frombuffer(px.samples,dtype=np.uint8).reshape(px.height,px.width,3).astype(np.int16)
            y=np.frombuffer(py.samples,dtype=np.uint8).reshape(py.height,py.width,3).astype(np.int16)
            diff=np.abs(x-y)
            fract=float(np.mean(np.max(diff,axis=2)>2))
            inner=diff[2:-2,2:-2] if diff.shape[0]>4 else diff
            measure.append((float(diff.mean()),fract,float(inner.mean())))
            if np.mean(np.max(inner,axis=2)>2)>.002:issues.append({'page':n+1,'kind':'inner raster difference','fraction':fract})
        pg.set_cropbox(old)
    tf=subprocess.run(['pdffonts',str(file)],capture_output=True,text=True,check=True).stdout
    fonts=[x for x in tf.splitlines()[2:] if x.strip()]
    all_emb=all(re.search(r'\byes\s+yes\s+yes\s+\d+\s+\d+\s*$',line) for line in fonts)
    if not all_emb:issues.append({'kind':'font embedding'})
    links=[ln for pg in o for ln in pg.get_links() if ln['kind']==fitz.LINK_GOTO]
    bookmarks=o.get_toc()
    if len(src_ids)>1:
        targets=[v[2]-1 for v in d.get_toc() if v[2]>1]
        if targets!=[v[2] for v in bookmarks]:issues.append({'kind':'bookmarks'})
        if sorted(l['page']+1 for l in links)!=sorted(targets):issues.append({'kind':'links'})
    return {'filename':file.name,'sha256':sha(file),'bytes':file.stat().st_size,'pages':len(o),'trim_mm':[W*25.4/72,H*25.4/72],'bleed_mm':a.bleed_mm,'media_mm':[(W+2*b)*25.4/72,(H+2*b)*25.4/72],'exact_text_pages':len(src_ids)-sum(x['kind']=='text' for x in issues),'rendered_trim_pages':len(measure),'max_mean_channel_diff_0_255':max(x[0] for x in measure),'max_fraction_pixels_diff_gt_2':max(x[1] for x in measure),'max_interior_mean_channel_diff_0_255':max(x[2] for x in measure),'source_images_same_decoded_pixels_pages':image_exact,'text_geometry_match_pages':geometry_exact,'max_text_geometry_delta_pt':max_geometry,'render_dpi':72,'all_fonts_embedded_unicode':all_emb,'links':len(links),'bookmarks':len(bookmarks),'min_body_span_margin_from_trim_pt':None if len(src_ids)==1 else min_margin,'issues':issues}
r={'source_pdf_sha256':sha(a.source),'source_pages':len(d),'paper_sha256':sha(a.paper),'cover_sha256':sha(a.cover),'profile':'Provisional RGB; no ICC de imprenta, ni certificación PDF/X. No imposición. Solo frente, no cubierta completa.','interior':audit(interior,list(range(1,len(d)))),'front':audit(front,[0])}
(a.out/'DE022_PRUEBA_GEOMETRIA.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(r,ensure_ascii=False))
# Reopen verified files for preview per PDF skill. Render full media pages.
pv=a.out.parent/'previews';pv.mkdir(exist_ok=True)
for file,ids in [(interior,[0,1,2,106,307,344,487,551]),(front,[0])]:
    o=fitz.open(file)
    for i in ids:
        o[i].get_pixmap(matrix=fitz.Matrix(1,1),alpha=False).save(pv/f'{file.stem}_{i+1:03}.png')
