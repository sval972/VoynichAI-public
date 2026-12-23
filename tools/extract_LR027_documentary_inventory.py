from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from pypdf import PdfReader
from tools.run_positional_inventory import load,dump,sha
R=Path('literature/raw/LR027');source=R/'Davis_2020_original_article_v1.pdf';receipt=load(R/'download_attempt2.json');assert receipt['status']==200 and sha(source)==receipt['sha256']
out=R/'text_pages_v1.json';inventory=R/'documentary_inventory_v1.json';assert not out.exists() and not inventory.exists()
reader=PdfReader(source);pages=[dict(PDF_page=i+1,text=page.extract_text()) for i,page in enumerate(reader.pages)];dump(out,pages)
mentions=[];unresolved=[]
pattern=re.compile(r'\b(?:fol(?:io|ios)?s?\.?\s+|ff?\.\s*|f)(\d{1,3})([rv])?(?:\d)?\b',re.I)
for row in pages:
 text=row['text']
 for m in pattern.finditer(text):
  number=int(m.group(1))
  if 1<=number<=116:mentions.append(dict(PDF_page=row['PDF_page'],group='f'+str(number),literal=m.group(0),suffix=m.group(2),offset=m.start()))
 for line in text.splitlines():
  if re.search(r'\b(?:fol(?:io|ios)?|quire|Figure|Table)\b',line,re.I) and (re.search(r'\d\s*[–-]\s*\d',line) or ('folio' in line.lower() and not pattern.search(line))):unresolved.append(dict(PDF_page=row['PDF_page'],line=line))
dump(inventory,dict(source_sha256=sha(source),text_sha256=sha(out),pages=len(pages),literal_mentions=mentions,groups=sorted({m['group'] for m in mentions},key=lambda g:int(g[1:])),range_and_unlocated_metadata_for_manual_review=unresolved,no_figures_rendered_or_native_features_derived=True,all_paper_examples_documentary_only_no_fresh_anchor=True,automatic_inventory_not_complete_until_manual_review=True))
print(dict(pages=len(pages),source_sha256=sha(source),groups=sorted({m['group'] for m in mentions},key=lambda g:int(g[1:])),unresolved_metadata_lines=len(unresolved)))
