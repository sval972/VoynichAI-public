from pathlib import Path
import sys,re,html
from html.parser import HTMLParser
from pypdf import PdfReader
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/LR004/v1');assert not O.exists();O.mkdir(parents=True);(O/'general_text').mkdir();metadata=load('data/metadata/LR004_distribution_sources_v1.json');records=[]
for row in metadata['records']:
 assert sha(row['path'])==row['sha256']
 if row['name']=='distribution_general_v3':
  reader=PdfReader(row['path']);assert len(reader.pages)==19
  for n,page in enumerate(reader.pages,1):text=page.extract_text();(O/'general_text'/f'page_{n:02d}.txt').write_text(text,encoding='utf-8');records.append(dict(page=n,characters=len(text),path=(O/'general_text'/f'page_{n:02d}.txt').as_posix()))
class AbstractOnly(HTMLParser):
 def __init__(self):super().__init__();self.depth=0;self.values=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if self.depth:
   if tag=='div':self.depth+=1
  elif tag=='div' and (a.get('id')=='abstract' or 'abstract' in a.get('class','').split()):self.depth=1
 def handle_endtag(self,tag):
  if self.depth and tag=='div':self.depth-=1
 def handle_data(self,data):
  if self.depth:self.values.append(data)
source=next(z for z in metadata['records'] if z['name']=='voynich_2013_primary_HTML');parser=AbstractOnly();parser.feed(Path(source['path']).read_text(encoding='utf-8'));abstract=' '.join(' '.join(parser.values).split());assert abstract and 'Voynich' in abstract;path=O/'voynich_2013_abstract_only.txt';path.write_text(abstract+'\n',encoding='utf-8');dump(O/'extraction.json',dict(general_preprint_version='0907.1558v3',general_pages=records,voynich_2013_abstract_only_path=path.as_posix(),native_table_figure_fulltext_consulted=False,global_corpus_parsed=False));print(dict(general_pdf_pages=19,voynich_abstract_characters=len(abstract),native_tables_figures_not_extracted=True))
