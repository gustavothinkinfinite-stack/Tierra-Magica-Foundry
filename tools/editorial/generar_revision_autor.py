#!/usr/bin/env python3
"""Genera una proyección provisional editable, sin cambiar el Maestro.
Requiere Python 3 y pandoc en PATH. Ejecutar desde la raíz del repositorio.
"""
import hashlib
import json
import re
import subprocess
from pathlib import Path
import zipfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
src = ROOT / "docs/Tierra_Magica_Manual_Maestro.md"
spec = json.loads((ROOT / "docs/editorial/seleccion_revision_autor.json").read_text(encoding="utf-8"))
raw = src.read_bytes()
blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
if blob != spec["source_blob"]:
    raise SystemExit("Cambió el Maestro: revisar manifiesto antes de convertir.")
lines = raw.decode("utf-8").split("\n")
if len(lines) != spec["source_lines"]:
    raise SystemExit("Cantidad de líneas incompatible.")
covered = sorted(n for a,b in spec["ranges"] + spec["excluded"] for n in range(a,b+1))
if covered != list(range(1,len(lines)+1)):
    raise SystemExit("Selección incompleta o solapada.")
body = "\n\n".join(spec["insertions"].get(str(a),"") + "\n".join(lines[a-1:b]) for a,b in spec["ranges"])
if len(re.findall(r"^## \d+\.",body,re.M)) != spec["chapter_count"]:
    raise SystemExit("Número de capítulos incompatible.")
out = ROOT / "dist/revision_autor"
out.mkdir(parents=True,exist_ok=True)
md = out / "Tierra_Magica_Revision_Autor_BORRADOR.md"
docx = md.with_suffix(".docx")
md.write_text(body,encoding="utf-8")
subprocess.run(["pandoc",str(md),"--from=markdown+pipe_tables-raw_html","--to=docx","--toc","--toc-depth=2","--metadata=title:Tierra Mágica — Manual Básico","--metadata=subtitle:Edición de revisión del autor · borrador provisional","--output",str(docx)],check=True)
with zipfile.ZipFile(docx) as z:
    if z.testzip() is not None:
        raise SystemExit("DOCX corrupto.")
    root = ET.fromstring(z.read("word/document.xml"))
    ns = {"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    tables = len(root.findall(".//w:tbl",ns))
    paragraphs = len(root.findall(".//w:p",ns))
    if not tables or not paragraphs:
        raise SystemExit("No se encontraron tablas o párrafos editables.")
manifest = {"source_blob":blob,"source_sha256":hashlib.sha256(raw).hexdigest(),"markdown_sha256":hashlib.sha256(md.read_bytes()).hexdigest(),"docx_sha256":hashlib.sha256(docx.read_bytes()).hexdigest(),"tables":tables,"paragraphs":paragraphs,"status":"borrador; cotejo textual y visual pendiente"}
(out / "manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(manifest,ensure_ascii=False,indent=2))
