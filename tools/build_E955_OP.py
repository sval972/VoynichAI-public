"""Declare hand expected owned marker cases and current-code evidence, before execution."""
from pathlib import Path
import sys,ast,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
r=read('data/metadata/E955_preregistration.json');assert r['before_relevant_code_inspection_or_execution']
for p,h in r['bindings'].items():assert sha(p)==h,p
base='results/E955/v1';(R/base).mkdir(parents=True,exist_ok=True)
anchors=[
 ('marker_flags','src/corpus/ivtff.py',"'paragraph_start': '<%>' in item['text'], 'paragraph_end': '<$>' in item['text'],",'Flags test literal presence in the current reconstructed record, not physical marker position.'),
 ('marker_cleaning','src/corpus/ivtff.py',"if value in {'%', '$'} or value.startswith('!') or re.fullmatch(r'@[A-Z]=.', value):",'Accepted paragraph annotations are removed by the text view.'),
 ('unwrap','src/corpus/ivtff.py',"pending += line[1:]",'A slash continuation contributes to one logical record before marker detection.'),
 ('derived_raw_lines','src/corpus/ivtff.py',r"yield start, number, '\n'.join(raw), pending",'Derived raw_source_lines joins physical strings with LF and is not an original-byte copy.'),
 ('raw_fields','src/corpus/ivtff.py',"'raw_source_lines': raw, 'raw_text': item['text'].strip(),",'Raw-named fields are derived strings; raw_text strips record-edge whitespace.'),
 ('source_hash_check','tools/build_corpus.py',"if hashlib.sha256(blob).hexdigest() != entry['sha256']:",'Original acquisition bytes are hash-checked before parsing.'),
 ('source_decode','tools/build_corpus.py',"rows, summary = parse_ivtff(blob.decode('ascii'), source, entry['sha256'])",'Build passes ASCII-decoded acquisition bytes to the parser.'),
 ('jsonl_row','tools/build_corpus.py',r"handle.write(json.dumps(row, ensure_ascii=False) + '\n')",'Build serializes the complete parser row to JSONL.'),
 ('sqlite_json_column','tools/build_corpus.py',"record_json TEXT",'SQLite schema stores complete row JSON; no direct paragraph columns declared here.'),
 ('sqlite_row_payload','tools/build_corpus.py',"int(r['line_analysis_eligible']), json.dumps(r)) for r in all_rows]",'SQLite payload includes the complete row, not a new physical annotation.'),
 ('runner_load','tools/run_baselines.py',"rows = [json.loads(line) for line in (ROOT / 'data/processed/loci.jsonl').read_text('utf-8').splitlines()]",'Old runner loads processed rows before its TRAIN selection; it is not executed here.'),
 ('runner_train','tools/run_baselines.py',"train = [r for r in rows if r['split'] == 'train']",'Metrics later receive TRAIN-selected rows; this code observation is not a rerun or historical exposure reconstruction.'),
 ('runner_eligible','tools/run_baselines.py',"eligible[source] = [r for r in selected if r['line_analysis_eligible']]",'Witness-specific eligibility is applied before position_test.'),
 ('runner_position','tools/run_baselines.py',"'position': position_test(eligible[source], args.permutations, bootstrap=args.bootstrap)",'The E002 entry passes the selected rows to the stratifying statistic.'),
 ('strata_start','src/statistics/baselines.py',"strata['paragraph_start'] = {str(value): effect_summary([r for r in rows if r['paragraph_start'] == value]) for value in [False, True]}",'Exploratory strata use stringified Boolean labels for marker presence.'),
 ('strata_end','src/statistics/baselines.py',"strata['paragraph_end'] = {str(value): effect_summary([r for r in rows if r['paragraph_end'] == value]) for value in [False, True]}",'Unmarked is a Boolean code state, not independently verified paragraph interior.'),
 ('export_columns','tools/export_line_metrics.py',"'paragraph_start_marker','paragraph_end_marker'",'Export names the two fields as marker columns.'),
 ('export_values','tools/export_line_metrics.py',"r['paragraph_start'],r['paragraph_end']",'Export carries the same row booleans.'),
 ('export_note','tools/export_line_metrics.py',"Boolean paragraph fields indicate marker presence only.",'Current export documentation already states the marker-only interpretation.'),
 ('origin_marker','src/corpus/ivtff_origin_ledger.py',"elif value in ['%','$']:piece(m.start(),m.end(),'','INLINE_METADATA_REMOVED',value,'PARAGRAPH')",'Origin sidecar preserves removed annotation spans; it does not locate physical manuscript strokes.'),
 ('origin_coordinates','src/corpus/ivtff_origin_ledger.py',"Unicode codepoints inside raw_text field; not UTF8bytes/glyphs",'Sidecar coordinates are raw-field character indices, not image geometry.'),
 ('canvas_not_joined','tools/build_corpus.py',"No inferred folio-to-image join; manual validation still required.",'Separate canvas inventory does not supply a verified locus-to-physical-paragraph link.'),
]
entries=[]
for ident,path,literal,claim in anchors:
 data=(R/path).read_bytes();needle=literal.encode('utf8');assert data.count(needle)==1,(ident,path);start=data.index(needle)
 entries.append(dict(id=ident,path=path,path_SHA256=sha(path),start_byte=start,end_byte=start+len(needle),literal_UTF8=literal,claim=claim,claim_kind='CURRENT_CODE_OBSERVATION_SINGLE_READER',confidence='HIGH_FOR_LITERAL_ONLY',line_start=data[:start].count(b'\n')+1))
safe=[]
for path in ['src/corpus/ivtff.py','src/corpus/ivtff_origin_ledger.py']:
 tree=ast.parse((R/path).read_bytes().decode('utf8','strict'))
 for node in tree.body:
  assert isinstance(node,(ast.Expr,ast.Import,ast.ImportFrom,ast.Assign,ast.FunctionDef)),path
  if isinstance(node,ast.Assign):
   for call in [x for x in ast.walk(node)if isinstance(x,ast.Call)]:
    assert isinstance(call.func,ast.Name)and call.func.id=='set'or isinstance(call.func,ast.Attribute)and isinstance(call.func.value,ast.Name)and call.func.value.id=='re'and call.func.attr=='compile',path
 safe.append(path)
write('data/metadata/E955_lineage_ledger.json',dict(utc=now(),assessment='ASSESSED',scope='CURRENT_CODE_ONLY',historical_execution_equivalence='UNVERIFIED_NOT_CHECKED_AGAINST_OLD_RESULT_PROVENANCE',physical_boundary_readiness='NOT_ESTABLISHED_BY_THIS_CODE_AUDIT',single_observer_interpretation_not_independently_certified=True,no_universal_absence_claim=True,stateless_legacy_modules_reviewed=safe,export_module_static_only_top_level_IO=True,unavailable_link_ids=[],entries=entries))
plain='abc.def.ghi';prefix='#=IVTFF Eva- 2.0\n<f999r>\n';cases=[]
def record(raw,start=False,end=False,clean=plain,eligible=True,n=1,kind='P0',locator='@',first=3,last=3,rawlines=None):
 line=f'<f999r.{n},{locator}{kind};O> '+raw
 return dict(paragraph_start=start,paragraph_end=end,text_without_comments=clean,line_analysis_eligible=eligible,raw_text=raw.strip(),raw_source_lines=line if rawlines is None else rawlines,source_line_start=first,source_line_end=last)
def add(name,doc,expected,status='COMPLETE'):
 path=base+'/owned_cases/'+name+'.bin';(R/path).parent.mkdir(parents=True,exist_ok=True);data=doc.encode('ascii');(R/path).open('xb').write(data)
 cases.append(dict(name=name,input_path=path,input_SHA256=hashlib.sha256(data).hexdigest(),input_bytes=len(data),expected_status=status,expected_rows=expected))
def one(name,raw,start=False,end=False,clean=plain,eligible=True,kind='P0',locator='@'):
 add(name,prefix+f'<f999r.1,{locator}{kind};O> '+raw+'\n',[record(raw,start,end,clean,eligible,kind=kind,locator=locator)])
one('absent',plain)
for label,mark,start,end in [('start','<%>',True,False),('end','<$>',False,True),('both','<%><$>',True,True)]:
 for pos in range(len(plain)+1):one(label+'_position_'+str(pos),plain[:pos]+mark+plain[pos:],start,end)
one('duplicate_start','<%><%>'+plain,True,False)
one('duplicate_end',plain+'<$><$>',False,True)
one('note_lookalike','<!% and $ noted>'+plain)
one('truncated_note','<!cut off>'+plain,eligible=False)
one('drawing','abc<->def.ghi',eligible=False)
one('uncertain_space','abc,def.ghi',clean='abc,def.ghi',eligible=False)
one('alternative','abc.[d:e].ghi',clean='abc.[d:e].ghi',eligible=False)
one('ligature','abc.{def}.ghi<$>',False,True,clean='abc.{def}.ghi',eligible=False)
one('literal_percent','abc.%def.ghi',clean='abc.%def.ghi',eligible=False)
one('empty_marked','<%><$>',True,True,clean='',eligible=False)
one('P1_marker',plain+'<$>',False,True,kind='P1')
one('nonprose_marked','<%>'+plain,True,False,kind='La',eligible=False)
one('invalid_locator','<%>'+plain,True,False,locator='!',eligible=False)
first='<%>'+plain+'<$>';doc=prefix+'<f999r.1,@P0;O> '+first+'\n<f999r.2,@P0;O> '+plain+'\n'
add('not_inherited',doc,[record(first,True,True),record(plain,n=2,first=4,last=4)])
doc='#=IVTFF Eva- 2.0\n<f999r> <%><$>\n<f999r.1,@P0;O> '+plain+'\n';add('page_header_marks_not_locus',doc,[record(plain)])
raw='<%>'+plain+'<$>';doc=prefix+'<f999r.1,@P0;O> '+raw+'\n';add('CRLF_input',doc.replace('\n','\r\n'),[record(raw,True,True)])
a='<f999r.1,@P0;O> abc.<%/';b='/>def.ghi<$>';doc=prefix+a+'\n'+b+'\n';expected=[record('abc.<%>def.ghi<$>',True,True,first=3,last=4,rawlines=a+'\n'+b)]
add('wrapped_marker',doc,expected);add('wrapped_CRLF',doc.replace('\n','\r\n'),expected)
for name,doc in [('unsupported_marker',prefix+'<f999r.1,@P0;O> <% >'+plain+'\n'),('unclosed_inline',prefix+'<f999r.1,@P0;O> abc.<%\n'),('nested_marker_note',prefix+'<f999r.1,@P0;O> <! note <%>>'+plain+'\n'),('unbalanced_alternative',prefix+'<f999r.1,@P0;O> <%>abc.[def.ghi\n'),('missing_header','<f999r>\n<f999r.1,@P0;O> '+plain+'\n'),('wrong_major',doc.replace('#=IVTFF Eva- 2.0','#=IVTFF Eva- 1.5')),('missing_continuation',prefix+a+'\n>def.ghi<$>\n'),('unterminated_wrap',prefix+a+'\n'),('duplicate_locus',prefix+'<f999r.1,@P0;O> '+plain+'\n<f999r.1,@P0;O> '+plain+'\n')]:add(name,doc,[],'REFUSED')
write('data/metadata/E955_owned_cases_plan.json',dict(utc=now(),before_legacy_function_execution=True,all_text_artificial=True,fake_folio='f999r',fake_source='OWNED_E955',no_real_folio_or_role_admission=True,raw_owned_source_bytes_preserved=True,derived_raw_source_lines_LF_not_original_byte_claim=True,cases=cases))
write('data/metadata/E955_static_review.json',dict(utc=now(),legacy_code_bindings={p:sha(p)for p in r['legacy_scientific_code_files']},current_code_only=True,historical_executed_code_version_not_verified=True,original_E002_results_not_opened_or_recomputed=True,legacy_functions_not_executed_yet=True,exporter_never_import_or_execute=True,raw_source_hash_vs_reconstructed_raw_fields_separate=True,protected_or_native_data_opens=0,physical_paragraph_status_unverified=True,ledger='data/metadata/E955_lineage_ledger.json',owned_plan='data/metadata/E955_owned_cases_plan.json',owned_case_count=len(cases),predictions_and_old_results_unchanged=True))
print('E955 current-code ledger and '+str(len(cases))+' hand-expected artificial cases declared; no legacy function, corpus or image executed.')
