from pathlib import Path
import sys,ast,json,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
assert read('data/metadata/E947_preregistration.json')['before_implementation_or_access']
names=['E946_clock.py','authorize_E946_call.py','issue_E946_launch_permit.py','prepare_E946_reading.py','record_E946_reading.py','E946_worker.py','E946_io.py','E946_driver.py','E946_contract.py','E946_reference.py','final_E946.py']
for name in names:
 s=(R/'tools'/name).read_text().replace('E946','E947')
 if name=='E946_contract.py':
  s=re.sub(r'^PATTERN=.*\n','',s,flags=re.M)
  a=s.index('    occurrences = []');s=s[:a]+'''    occurrences=[];coverage=[]
    folded=window.translate(str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'))
    for index,words in enumerate([['gasparis','schotti'],['schola','steganographica']]):
        pat=re.compile(r'(?<![A-Za-z0-9_])'+r'\\s+'.join(words)+r'(?![A-Za-z0-9_])')
        found=[]
        for match in pat.finditer(folded):
            if match.end()==len(window) and remainder:continue
            found.append(dict(phrase_index=index,start=match.start(),end=match.end(),literal=window[match.start():match.end()]))
        if len(found)>20:raise ValueError('phrase occurrence cap')
        coverage.append(bool(found));occurrences.extend(found)
    occurrences.sort(key=lambda x:(x['start'],x['end'],x['phrase_index']))
    return dict(representation=mode,full_representation_scalars=len(full),serialized_return_bytes=len(serialized),window_scalars=len(window),unread_remainder_scalars=remainder,window=window,
        full_representation_UTF8_SHA256=hashlib.sha256(full.encode('utf8')).hexdigest(),unread_remainder_UTF8_SHA256=hashlib.sha256(full[8000:].encode('utf8')).hexdigest(),window_UTF8_SHA256=hashlib.sha256(window.encode('utf8')).hexdigest(),
        literal_occurrences=occurrences,phrase_coverage=coverage,tool_raised=envelope['tool_raised'],prediction_pass=None if envelope['tool_raised']else all(coverage),literal_presence_not_source_authentication=True)
'''
 if name=='E946_reference.py':
  a=s.index(' window=text[:8000]');s=s[:a]+''' window=text[:8000];tail=len(text)-len(window);occ=[];coverage=[]
 wordchars=set(string.ascii_letters+string.digits+'_')
 def lower(c):return chr(ord(c)+32)if 'A'<=c<='Z'else c
 for index,words in enumerate([['gasparis','schotti'],['schola','steganographica']]):
  found=[]
  for start in range(len(window)):
   if start and window[start-1]in wordchars:continue
   end=start;ok=True
   for wi,word in enumerate(words):
    if wi:
     initial=end
     while end<len(window)and window[end].isspace():end+=1
     if end==initial:ok=False;break
    for letter in word:
     if end>=len(window)or lower(window[end])!=letter:ok=False;break
     end+=1
    if not ok:break
   if not ok or(end<len(window)and window[end]in wordchars)or(end==len(window)and tail):continue
   found.append(dict(phrase_index=index,start=start,end=end,literal=window[start:end]))
  if len(found)>20:raise ValueError('phrase cap')
  coverage.append(bool(found));occ.extend(found)
 occ.sort(key=lambda x:(x['start'],x['end'],x['phrase_index']))
 return dict(representation=kind,full_representation_scalars=len(text),serialized_return_bytes=size,window_scalars=len(window),unread_remainder_scalars=tail,window=window,
  full_representation_UTF8_SHA256=hashlib.sha256(text.encode('utf8')).hexdigest(),unread_remainder_UTF8_SHA256=hashlib.sha256(text[8000:].encode('utf8')).hexdigest(),window_UTF8_SHA256=hashlib.sha256(window.encode('utf8')).hexdigest(),
  literal_occurrences=occ,phrase_coverage=coverage,tool_raised=raw['tool_raised'],prediction_pass=None if raw['tool_raised']else all(coverage),literal_presence_not_source_authentication=True)
'''
 if name=='E946_driver.py':
  s=s.replace("'CANDIDATE_LITERAL_URL_ONLY'if proj['selected_URL']else'NO_CANDIDATE_IN_REGISTERED_WINDOW'","'LITERAL_AUTHOR_TITLE_COVERAGE_ONLY'if proj['prediction_pass']else'LITERALS_NOT_BOTH_PRESENT'")
  s=s.replace('no_page_dataset_image_native_or_model_admission=True','managed_excerpt_not_complete_PDF_or_historical_authentication=True,no_native_dataset_or_model_admission=True')
 ast.parse(s);(R/'tools'/name.replace('E946','E947')).open('xb').write(s.encode())
s=(R/'data/metadata/E946_capture_code.js.txt').read_text().replace('E946','E947');a=s.index('const args=');b=s.index(';',a)
s=s[:a]+'const args='+json.dumps(read('data/metadata/E947_tool_plan.json')['calls'][0],separators=(',',':'))+s[b:]
(R/'data/metadata/E947_capture_code.js.txt').open('xb').write(s.encode())
write('data/metadata/E947_version_lineage.json',dict(utc=now(),old_versions_preserved=True,new_literal_phrase_predicate=True,old_code_bindings={f'tools/{n}':sha(f'tools/{n}')for n in names},capture_old_SHA256=sha('data/metadata/E946_capture_code.js.txt')))
print('E947 separate phrase scanners/window/driver/capture created; no source access.')
