"""Prepare independent record projections and versioned claim gates; no source open."""
from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
r=read('data/metadata/E957_preregistration.json');assert r['before_implementation_or_record_open']
for p,h in r['bindings'].items():assert sha(p)==h,p
for name in ['E956_io.py','E956_clock.py','authorize_E956_call.py']:
 s=(R/'tools'/name).read_text('utf8').replace('E956','E957')
 if name=='authorize_E956_call.py':s=s.replace('frozen search','frozen open')
 ast.parse(s);(R/'tools'/name.replace('E956','E957')).open('x',encoding='utf8').write(s)
head=(R/'tools/E947_contract.py').read_text('utf8');head=head[:head.index('    window = full[:8000]')]
head=head.replace("if envelope.get('call_args') != call or type(envelope['tool_raised']) is not bool:","if envelope.get('call_args') != call or json.dumps(envelope.get('call_args'),sort_keys=True,separators=(',',':'),allow_nan=False)!=json.dumps(call,sort_keys=True,separators=(',',':'),allow_nan=False) or type(envelope['tool_raised']) is not bool:")if "type(envelope['tool_raised'])"in head else head.replace("if envelope.get('call_args') != call or type(envelope.get('tool_raised')) is not bool:","if envelope.get('call_args') != call or json.dumps(envelope.get('call_args'),sort_keys=True,separators=(',',':'),allow_nan=False)!=json.dumps(call,sort_keys=True,separators=(',',':'),allow_nan=False) or type(envelope.get('tool_raised')) is not bool:")
bodyA=r'''    window=full[:16000];remainder=len(full)-len(window)
    folded=window.translate(str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'))
    patterns=[re.compile(r'(?<![A-Za-z0-9_])(?:horae\-lsv2|horae_lsv2)(?![A-Za-z0-9_])'),re.compile(r'(?<![A-Za-z0-9_])10\.5281/zenodo\.16919911(?=$|[\s"\x27\[\](){}<>,`])')]
    occurrences=[];coverage=[]
    for group,pattern in enumerate(patterns):
        matches=[]
        for match in pattern.finditer(folded):
            if match.end()==len(window) and remainder:continue
            matches.append(dict(phrase_index=group,start=match.start(),end=match.end(),literal=window[match.start():match.end()]))
        if len(matches)>64:raise ValueError('identity occurrence cap')
        coverage.append(bool(matches));occurrences.extend(matches)
    occurrences.sort(key=lambda x:(x['start'],x['end'],x['phrase_index']))
    return dict(representation=mode,full_representation_scalars=len(full),serialized_return_bytes=len(serialized),window_scalars=len(window),unread_remainder_scalars=remainder,window=window,
        full_representation_UTF8_SHA256=hashlib.sha256(full.encode('utf8')).hexdigest(),unread_remainder_UTF8_SHA256=hashlib.sha256(full[16000:].encode('utf8')).hexdigest(),window_UTF8_SHA256=hashlib.sha256(window.encode('utf8')).hexdigest(),literal_occurrences=occurrences,phrase_coverage=coverage,record_identity_literals_pass=not envelope['tool_raised']and all(coverage),tool_raised=envelope['tool_raised'],prediction_pass=None if envelope['tool_raised']else all(coverage),literal_presence_not_source_authentication=True)
'''
# The raw factory literal contains doubled regex escapes for readable generation;
# reduce those pairs once in generated Python source, not in any source document.
bodyA=bodyA.replace('\\\\','\\');s=head+bodyA;ast.parse(s);(R/'tools/E957_project_A.py').open('x',encoding='utf8').write(s)
head=(R/'tools/E947_reference.py').read_text('utf8');head=head[:head.index(' window=text[:8000]')]
head=head.replace("if raw.get('call_args')!=expected or type(raw.get('tool_raised'))!=bool:","if raw.get('call_args')!=expected or json.dumps(raw.get('call_args'),sort_keys=True,separators=(',',':'),allow_nan=False)!=json.dumps(expected,sort_keys=True,separators=(',',':'),allow_nan=False)or type(raw.get('tool_raised'))!=bool:")
bodyB=r''' window=''.join(ch for i,ch in enumerate(text)if i<16000);tail=len(text)-len(window);occ=[];coverage=[]
 wordchars=set(string.ascii_letters+string.digits+'_');ends=set('"\x27[](){}<>,`')
 def lower(ch):return chr(ord(ch)+32)if 'A'<=ch<='Z'else ch
 for group,alternatives in enumerate([['horae-lsv2','horae_lsv2'],['10.5281/zenodo.16919911']]):
  found=[]
  for start in range(len(window)):
   if start and window[start-1]in wordchars:continue
   for word in alternatives:
    end=start;ok=True
    for letter in word:
     if end>=len(window)or lower(window[end])!=letter:ok=False;break
     end+=1
    if not ok:continue
    if end<len(window):
     if group==0 and window[end]in wordchars:continue
     if group==1 and not(window[end].isspace()or window[end]in ends):continue
    if end==len(window)and tail:continue
    found.append(dict(phrase_index=group,start=start,end=end,literal=window[start:end]));break
  if len(found)>64:raise ValueError('identity cap')
  coverage.append(bool(found));occ.extend(found)
 occ.sort(key=lambda x:(x['start'],x['end'],x['phrase_index']))
 return dict(representation=kind,full_representation_scalars=len(text),serialized_return_bytes=size,window_scalars=len(window),unread_remainder_scalars=tail,window=window,full_representation_UTF8_SHA256=hashlib.sha256(text.encode('utf8')).hexdigest(),unread_remainder_UTF8_SHA256=hashlib.sha256(text[16000:].encode('utf8')).hexdigest(),window_UTF8_SHA256=hashlib.sha256(window.encode('utf8')).hexdigest(),literal_occurrences=occ,phrase_coverage=coverage,record_identity_literals_pass=not raw['tool_raised']and all(coverage),tool_raised=raw['tool_raised'],prediction_pass=None if raw['tool_raised']else all(coverage),literal_presence_not_source_authentication=True)
'''
bodyB=bodyB.replace('\\\\','\\');s=head+bodyB;ast.parse(s);(R/'tools/E957_project_B.py').open('x',encoding='utf8').write(s)
replacements=[('GT_DEFINITION','ANNOTATION_MEANING'),('GT_CREATION','ANNOTATION_CONSTRUCTION'),('GT_UNCERTAINTY','ANNOTATION_UNCERTAINTY'),('CURRENT_GRPOLY_REFERENCE','CURRENT_HORAE_ANNOTATIONS'),('CURRENT_PAPER_GENERAL','CURRENT_RECORD_GENERAL'),('INK_PIXELS','PHYSICAL_PARAGRAPHS'),('qualifying_GT_indices','qualifying_paragraph_indices'),('INK_REFERENCE_AND_TRAIN_DOCUMENTED_ONLY','PARAGRAPH_REFERENCE_AND_TRAIN_DOCUMENTED_ONLY'),('INK_REFERENCE_ONLY_TRAIN_NOT_ESTABLISHED','PARAGRAPH_REFERENCE_ONLY_TRAIN_NOT_ESTABLISHED'),('REFERENCE_READINESS_NOT_ESTABLISHED','PARAGRAPH_REFERENCE_READINESS_NOT_ESTABLISHED'),('NOT_READY_ESSENTIAL_TEXT_MEANING','UNASSESSED_RECORD_MEANING_OR_IDENTITY'),('SOURCE_VERSION_READINESS_DISAGREEMENT','CLAIM_VIEW_READINESS_DISAGREEMENT'),('documentary_claims_not_physical_inktruth_or_data_admission','documentary_claims_not_independent_boundary_truth_or_data_admission'),('4096','16000')]
for role in ['A','B']:
 s=(R/('tools/E952_claims_'+role+'.py')).read_text('utf8')
 for old,new in replacements:s=s.replace(old,new)
 if role=='A':
  target="  for k in ['observations','inferences','unknowns']:";assert target in s;s=s.replace(target,"  if c['assessable']and f.get('record_identity_literals_pass')is not True:raise ValueError('identity not established')\n"+target)
 else:
  target="  for field in ('observations','inferences','unknowns'):";assert target in s;s=s.replace(target,"  if value['assessable']and frame.get('record_identity_literals_pass')is not True:raise ValueError('identity not established')\n"+target)
  helper="def word_count(text):\n count=0;inside=False\n for ch in text:\n  if ch.isspace():inside=False\n  elif not inside:count+=1;inside=True\n return count\n\n"
  s=s.replace('def check(ledger,frames):',helper+'def check(ledger,frames):').replace('len(literal.split())','word_count(literal)')
 ast.parse(s);(R/('tools/E957_claims_'+role+'.py')).open('x',encoding='utf8').write(s)
s=(R/'data/metadata/E956_capture_code.js.txt').read_text('utf8').replace('E956','E957');a=s.index('const args=');b=s.index(';',a);s=s[:a]+'const args='+json.dumps(read('data/metadata/E957_tool_plan.json')['calls'][0],separators=(',',':'))+s[b:];(R/'data/metadata/E957_capture_code.js.txt').open('x',encoding='utf8').write(s)
s=(R/'tools/E952_control_worker.py').read_text('utf8');(R/'tools/E957_control_worker.py').open('x',encoding='utf8').write(s)
write('data/metadata/E957_version_lineage.json',dict(utc=now(),old_versions_preserved=True,old_projection_code={p:sha(p)for p in ['tools/E947_contract.py','tools/E947_reference.py']},old_claim_code={p:sha(p)for p in ['tools/E952_claims_A.py','tools/E952_claims_B.py']},new_window_scalars=16000,new_identity_groups_and_caps=64,strict_JSON_argument_type_comparison=True,new_paragraph_scope_field_abstraction_gates=True,single_source_two_program_frames_not_two_witnesses=True,reference_manual_word_counter=True,no_record_open=True))
print('E957 independent16k projections and paragraph/TRAIN gates prepared; source still unopened by separate request.')
