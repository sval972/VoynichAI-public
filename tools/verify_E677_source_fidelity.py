"""Independent byte/ID/edition replay, without producer parser/comparator."""
from pathlib import Path
from datetime import datetime,timezone
import sys,re,collections,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_delivery_v2','qualification_freeze','source_code_freeze','input_freeze','output_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E677_'+n+'.json')['bindings'])
for tag in ['E677_MANIFEST_QUALIFICATION_DELIVERY_V2','E677_SOURCE_INPUTS','E677_EXACT_SOURCE_COMPARISON']:check_guard(tag)
def scan(raw):
    records=[];offset=0
    for part in raw.split(b'\n'):
        if offset==len(raw):break
        end=offset+len(part)+(1 if offset+len(part)<len(raw) else 0);piece=raw[offset:end];delim='CRLF' if piece.endswith(b'\r\n') else 'LF' if piece.endswith(b'\n') else 'NONE';stop=end-(2 if delim=='CRLF' else 1 if delim=='LF' else 0);payload=raw[offset:stop];tab=payload.find(b'\t');key=None if tab<0 else payload[:tab].decode('utf8');text=None if tab<0 else payload[tab+1:].decode('utf8');m=None if key is None else re.fullmatch('([1-9][0-9]*)-([1-9][0-9]*)',key)
        records.append(dict(row_index=len(records),start_byte=offset,end_byte=end,newline_kind=delim,raw_utf8_text=piece.decode('utf8'),id_text=key,payload_text=text,payload_byte_interval=None if tab<0 else [offset+tab+1,stop],id_valid=m is not None,page_id=None if m is None else m[1],page_line_ordinal=None if m is None else int(m[2]),status='VALID_ID' if m is not None else 'NO_TAB' if tab<0 else 'INVALID_ID'));offset=end
    assert b''.join(x['raw_utf8_text'].encode() for x in records)==raw
    return records
def transform(s,v):
    if v=='RAW_PAYLOAD':return s
    if v=='ASCII_OUTER_TRIM':return s.strip(' \t')
    assert v=='NONLAYOUT';return ''.join(c for c in s if not c.isspace())
def check_comparison(old,new,result):
    valid=[r for r in new if r['id_valid']];invalid=[r for r in new if not r['id_valid']];expectedids=sorted({r['id_text'] for r in old}|{r['id_text'] for r in valid});assert [r['id_text'] for r in result['records']]==expectedids and result['invalid_author_rows']==invalid
    for rr in result['records']:
        a=[r for r in old if r['id_text']==rr['id_text']];b=[r for r in valid if r['id_text']==rr['id_text']];assert a==rr['old_rows'] and b==rr['author_rows'];status='DUPLICATE_ID_BLOCKS_PAIRING' if len(a)>1 or len(b)>1 else 'AUTHOR_ONLY' if not a else 'OLD_ONLY' if not b else 'UNIQUE_PAIR';assert rr['status']==status
        if status!='UNIQUE_PAIR':assert not rr['views'];continue
        assert set(rr['views'])=={'RAW_PAYLOAD','ASCII_OUTER_TRIM','NONLAYOUT'}
        for view,record in rr['views'].items():
            left=transform(a[0]['payload_text'],view);right=transform(b[0]['payload_text'],view);assert record==dict(old=left,author=right,equal=left==right)
    assert result.get('all_old_rows_retained',True) and result.get('all_author_rows_retained',True)
q=read('results/E677/v1/QUALIFICATION/all_cases.jsonl.gz');assert len(q)==2048
for case in q:
    rows=scan(bytes.fromhex(case['raw_hex']));assert rows==case['index']['rows'];check_comparison(case['old_rows'],rows,case['comparison'])
source=load('results/E677/v1/INPUT/source_inputs.json');author=[]
for index in source['author_indexes']:
    raw=Path(index['source_path']).read_bytes();assert sha(index['source_path'])==index['source_sha256'];rows=scan(raw);assert rows==index['index']['rows'] and len(raw)==index['index']['indexed_bytes']
    author.extend(dict(**r,author_split_label=index['source_label'],source_path=index['source_path'],source_sha256=index['source_sha256'],source_role='TRUTH_ONLY_DEVELOPMENT') for r in rows)
assert author==source['author_rows'];oldpath=Path('data/raw/authentic_ciphers/LR080_delivery_v2/german_deciphered/hop_0.body');raw=oldpath.read_bytes();cursor=0;page=None;ordinal=0;manual=[]
for line_index,piece in enumerate(raw.splitlines(keepends=True)):
    end=cursor+len(piece);newline='CRLF' if piece.endswith(b'\r\n') else 'LF' if piece.endswith(b'\n') else 'NONE';body=piece[:-2] if newline=='CRLF' else piece[:-1] if newline=='LF' else piece;payload=body.decode();content=payload.lstrip(' \t');m=re.fullmatch(r'##[ \t]*PAGE[ \t]+([0-9]+)[ \t]*',content)
    if m:page=m[1];ordinal=0
    elif content and not content.startswith('##'):
        ordinal+=1;manual.append(dict(id_text=page+'-'+str(ordinal),page_id=page,page_line_ordinal=ordinal,payload_text=payload,line_index=line_index,interval=[cursor,end],newline=newline,raw_text=piece.decode()))
    cursor=end
assert cursor==len(raw) and len(manual)==len(source['old_rows'])==1819
aligned=read('results/E674/v1/SOURCE/source_alignment.jsonl.gz')[0]['candidate_pairs']
for rec,saved,pair in zip(manual,source['old_rows'],aligned):
    for key in ['id_text','page_id','page_line_ordinal','payload_text']:assert rec[key]==saved[key]
    assert saved['source_pair']==pair and pair['answer_v1_line_index']==rec['line_index'] and pair['answer_raw_byte_interval']==rec['interval'];assert saved['answer_raw_utf8_text']==rec['raw_text'] and saved['answer_newline_kind']==rec['newline'] and saved['answer_source_sha256']==sha(oldpath)
comparison=dict(records=read('results/E677/v1/COMPARISON/all_id_comparisons.jsonl.gz'),invalid_author_rows=load('results/E677/v1/COMPARISON/invalid_author_rows.json'));check_comparison(source['old_rows'],author,comparison);s=load('results/E677/v1/COMPARISON/summary.json');assert s['statuses']==dict(collections.Counter(r['status'] for r in comparison['records']));assert s['invalid_author_rows']==len(comparison['invalid_author_rows'])
for view,counts in s['view_counts'].items():assert counts==dict(collections.Counter('EXACT' if r['views'][view]['equal'] else 'DIFFERENT' for r in comparison['records'] if r['status']=='UNIQUE_PAIR'))
for name in ['train','valid','test']:
    rs=[r for r in author if r['author_split_label']==name and r['id_valid']];pages=sorted({r['page_id'] for r in rs},key=int);duplicates=sorted(k for k,n in collections.Counter(r['id_text'] for r in rs).items() if n>1);assert pages==s['author_page_id_sets'][name] and duplicates==s['author_split_duplicate_ids'][name]
for c in s['author_split_intersections']:
    a=[r for r in author if r['author_split_label']==c['a'] and r['id_valid']];b=[r for r in author if r['author_split_label']==c['b'] and r['id_valid']];assert c['id_intersection']==sorted({r['id_text'] for r in a}&{r['id_text'] for r in b}) and c['page_intersection']==sorted({r['page_id'] for r in a}&{r['page_id'] for r in b},key=int)
dump(Path('results/E677/v1/independent_audit.json'),dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),qualification_cases=2048,old_rows=1819,author_rows=1814,all_source_bytes_and_ids_replayed=True,statuses=s['statuses'],view_counts=s['view_counts'],invalid_author_rows=s['invalid_author_rows'],no_producer_parser_comparator_imports=True,no_source_repair_or_fuzzy_matching=True));print(dict(all_complete=True,statuses=s['statuses'],view_counts=s['view_counts']))
