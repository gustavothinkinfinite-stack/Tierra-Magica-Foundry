#!/usr/bin/env python3
"""Actualizar los números de página a partir del PDF provisional, preservando enlaces."""
import sys,json,re,fitz
from docx import Document
from pathlib import Path
docx,pdf,idxfile=map(Path,sys.argv[1:4]);d=Document(docx);p=fitz.open(pdf);toc=p.get_toc();idx=json.loads(idxfile.read_text())
runs=[r for q in d.paragraphs[:70] for r in q.runs if re.fullmatch(r'\t000',r.text)]
assert len(runs)==len(idx)==59
for r,(title,name,style) in zip(runs,idx):
 matches=[t for t in toc if t[1]==title];assert len(matches)==1,(title,matches)
 r.text='\t'+str(matches[0][2])
d.save(docx);print('59 números de índice recalculados')
