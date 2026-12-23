"""Narrow source-readiness inventories; no historical statistical inference."""
import hashlib,re,unicodedata,difflib
from collections import Counter
from src.corpus.structured_tei import parse,local,Node,TEI

def sha_text(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def text_inventory(s):
 return {'codepoints':len(s),'types':len(set(s)),'private_use_occurrences':sum(unicodedata.category(c)=='Co' for c in s),'private_use_types':len({c for c in s if unicodedata.category(c)=='Co'}),'replacement_characters':s.count('\ufffd'),'linefeeds':s.count('\n'),'carriage_returns':s.count('\r'),'leading_ascii_spaces':len(s)-len(s.lstrip(' ')),'trailing_ascii_spaces':len(s)-len(s.rstrip(' '))}
def edits(a,b):
 out=[]
 for tag,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
  if tag!='equal':out.append({'operation':tag,'source_start':i,'source_end':j,'target_start':k,'target_end':l,'source_sha256':sha_text(a[i:j]),'target_sha256':sha_text(b[k:l]),'source_codepoints':dict(sorted(Counter(f'U+{ord(c):04X}' for c in a[i:j]).items())),'target_codepoints':dict(sorted(Counter(f'U+{ord(c):04X}' for c in b[k:l]).items()))})
 return out

def cleaning_stages(s):
 # No R runtime claim: declared Python replay of the upstream operations.
 assert '#' not in s,'Upstream scan comment semantics require a separate audit'
 assert '\r' not in s,'Unexpected raw newline convention'
 stages=[('original_utf8',s)]
 def add(name,value):stages.append((name,value))
 add('join_lines_with_ascii_space',' '.join(s.splitlines()))
 add('lowercase',stages[-1][1].lower())
 add('remove_square_brackets',re.sub(r'[\[\]]','',stages[-1][1]))
 add('remove_ascii_digits_and_period',re.sub(r'[0-9.]','',stages[-1][1]))
 add('collapse_repeated_ascii_spaces',re.sub(' {2,}',' ',stages[-1][1]))
 add('remove_question_marks',stages[-1][1].replace('?',''))
 value=stages[-1][1];rare={c for c,n in Counter(value).items() if n/len(value)<=.0001} if value else set()
 # Upstream uses regex removal: zero rare symbols on these tiny sources, or fail.
 if rare:raise ValueError('Nonempty rare-symbol set needs explicit regex semantics')
 add('rare_filter_noop',value);add('write_terminal_linefeed',value+'\n')
 return stages

def case_inventory(raw,dtd):
 root,meta=parse(raw,{'../schema/entities.dtd':dtd});nodes=[root,*root.elements()];body=next(n for n in nodes if n.tag==TEI+'|body');bn=[body,*body.elements()]
 def record(n):return {'tag':n.tag,'attrs':n.attrs,'path':n.path,'text_sha256':sha_text(n.text()),'text_codepoints':len(n.text())}
 def small(n):return {'attrs':n.attrs,'text':n.text()}
 names=['idno','locus','language','handNote','samplingDecl','graphic'];fields={name:[small(n) for n in nodes if local(n.tag)==name] for name in names}
 choices=[]
 for n in bn:
  if n.tag==TEI+'|choice':choices.append({'path':n.path,'branches':[record(c) for c in n.children if isinstance(c,Node)],'descendant_tags':dict(sorted(Counter(local(c.tag) for c in n.elements()).items()))})
 return {'element_counts':meta['element_counts'],'body_element_counts':dict(sorted(Counter(n.tag for n in bn).items())),'xml_ids':meta['xml_ids'],'external_reads':meta['external_reads'],'entity_declarations':len(meta['entity_declarations']),'fields':fields,'choices':choices,'body_divisions':[record(n) for n in bn if local(n.tag)=='div'],'translation_links':[small(n) for n in bn if local(n.tag)=='link'],'glyphs':[record(n) for n in bn if local(n.tag)=='g'],'body_interventions':{k:sum(local(n.tag)==k for n in bn) for k in ['gap','supplied','unclear','add','del','sic','corr']},'body_text_sha256_all_branches':sha_text(body.text()),'body_text_is_not_clean_reading':True}
