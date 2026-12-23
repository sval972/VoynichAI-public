from pathlib import Path
import sys,unittest,random,re,collections
sys.path.insert(0,str(Path.cwd()))
from src.corpus.author_line_manifest import index_manifest,compare_exact_ids
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E677_code_freeze.json')['bindings']);suite=unittest.defaultTestLoader.discover('tests',pattern='test_author_line_manifest.py');assert suite.countTestCases()==17;assert unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();rng=random.Random(677);cases=[]
for i in range(2048):
    raw=b''
    for j in range(rng.randrange(9)):
        key=rng.choice([f'{rng.randrange(1,6)}-{rng.randrange(1,6)}','01-1','1-0','bad','١-1',''])
        value=''.join(rng.choice('a Äअ\t#N{}*\r') for _ in range(rng.randrange(12)));sep=rng.choice(['\t',' ']);end=rng.choice(['\n','\r\n']) if j<7 else ''
        raw+=(key+sep+value+end).encode('utf8')
    d=index_manifest(raw);assert b''.join(r['raw_utf8_text'].encode('utf8') for r in d['rows'])==raw and d['indexed_bytes']==len(raw)
    # Separate byte line scanner and explicit ASCII ID grammar.
    cursor=0;manual=[]
    while cursor<len(raw):
        en=cursor
        while en<len(raw) and raw[en]!=10:en+=1
        if en<len(raw):en+=1
        piece=raw[cursor:en];core=piece[:-2] if piece.endswith(b'\r\n') else piece[:-1] if piece.endswith(b'\n') else piece;parts=core.split(b'\t',1);identifier=None if len(parts)==1 else parts[0].decode();payload=None if len(parts)==1 else parts[1].decode();valid=bool(identifier is not None and re.fullmatch('[1-9][0-9]*-[1-9][0-9]*',identifier));manual.append((cursor,en,identifier,payload,valid));cursor=en
    assert manual==[(r['start_byte'],r['end_byte'],r['id_text'],r['payload_text'],r['id_valid']) for r in d['rows']]
    old=[dict(id_text=f'{rng.randrange(1,6)}-{rng.randrange(1,6)}',payload_text=rng.choice(['a',' a ','N','#N','a b','ab'])) for _ in range(rng.randrange(9))];result=compare_exact_ids(old,d['rows']);assert result['all_author_rows_retained'] and result['all_old_rows_retained']
    for row in result['records']:
        left=[r for r in old if r['id_text']==row['id_text']];right=[r for r in d['rows'] if r['id_valid'] and r['id_text']==row['id_text']];assert left==row['old_rows'] and right==row['author_rows'];unique=len(left)==len(right)==1
        assert (row['status']=='UNIQUE_PAIR')==unique
        if unique:
            for view,vr in row['views'].items():
                def v(s):return s if view=='RAW_PAYLOAD' else s.strip(' \t') if view=='ASCII_OUTER_TRIM' else ''.join(c for c in s if not c.isspace())
                assert vr==dict(old=v(left[0]['payload_text']),author=v(right[0]['payload_text']),equal=v(left[0]['payload_text'])==v(right[0]['payload_text']))
    cases.append(dict(case=i,raw_hex=raw.hex(),old_rows=old,index=d,comparison=result))
out=Path('results/E677/v1/QUALIFICATION');out.mkdir(exist_ok=False);savegz(out/'all_cases.jsonl.gz',cases);dump(out/'qualification.json',dict(all_complete=True,fixtures=17,cases=2048,independent_byte_scanner_and_exact_id_checks=True,no_source_text_used=True));print(dict(fixtures=17,cases=2048))
