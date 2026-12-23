from pathlib import Path
from collections import Counter
import sys,unittest,random
sys.path.insert(0,str(Path.cwd()))
from src.corpus.whitespace_word_runs import word_runs,source_window_origin
from src.statistics.boundary_window_features import feature_keys,feature_matches,window_denominators,matching_windows
from src.statistics.nullable_copy_shapes import nullable_parameters
from tools.E690_independent_windows import runs,enumerate_questions
from tools.E689_independent_nullable import accepted
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E690_code_freeze.json')['bindings']);suite=unittest.defaultTestLoader.discover('tests',pattern='test_whitespace_window_features.py');assert suite.countTestCases()==25 and unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();rng=random.Random(690);cases=[];windows=matches=0
for case in range(1024):
    spans=[];offset=0
    def add(kind,text):
        global offset
        n=len(text.encode('utf8'));spans.append(dict(index=len(spans),kind=kind,text=text,start_byte=offset,end_byte=offset+n,flags=[]));offset+=n
    if rng.randrange(2):add('SOURCE_HEADER','Metadata\n')
    for i in range(rng.randrange(7)):
        if i:
            gap=rng.choice([' ','\t',' \t ','\n',', ','~~','1']);add('STRUCTURAL_CONTINUATION' if gap=='~~' else 'NUMBER' if gap=='1' else 'OTHER',gap)
        add('WORD',''.join(rng.choice('ABλ') for _ in range(rng.randrange(1,8))))
    if rng.randrange(2):add('OTHER',' \n')
    raw=b''.join(s['text'].encode('utf8') for s in spans);actual=list(word_runs(spans));assert actual==runs(spans);roles={u:rng.choice(['NULL','COPY','LITERAL']) for u in 'abc'};root=''.join(rng.choice('abc') for _ in range(rng.randrange(1,5)));e=rng.choice([2,3]);L=rng.choice([1,2]);p=nullable_parameters(root,e,roles,L);selected=feature_keys(p);base=[(mode,e,d,r) for e in [2,3] for d in range(1,5) for mode,r in [('POWER',0),('HOMOGENEOUS',0),('CARRY',1)] if d>r];features=sorted(set(base+selected));result=[]
    for run in actual:
        denoms,expected=enumerate_questions(run,features);assert denoms=={str(length):window_denominators(run,length) for length in sorted({k[1]*k[2] for k in features})};observed=[]
        for m in matching_windows(run,features):
            a,z=m['joined_interval'];origin=source_window_origin(run,a,z);assert ''.join(piece['literal_text'] for piece in origin['pieces'])==m['literal_text']
            for piece in origin['pieces']:assert raw[slice(*piece['source_byte_interval'])].decode()==piece['literal_text']
            observed.append(dict(**m,stratum=origin['stratum']))
        assert observed==expected;windows+=sum(sum(c.values()) for c in denoms.values());matches+=len(observed)
        for a in range(len(run['joined_text'])):
            for z in range(a+1,len(run['joined_text'])+1):
                text=run['joined_text'][a:z];assert accepted(text,root,e,roles,L)==any(feature_matches(text,f) for f in selected)
        result.append(dict(run=run,denominators=denoms,matching_windows=observed))
    cases.append(dict(case=case,raw_utf8=raw.decode(),spans=spans,parameters=p,selected_features=selected,features=features,run_results=result))
out=Path('results/E690/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);savegz(out/'all_cases.jsonl.gz',cases);dump(out/'summary.json',dict(all_complete=True,fixtures=25,cases=1024,enumerated_windows=windows,matching_windows=matches,independent_character_label_strata_and_shape_mapping=True));print(load(out/'summary.json'))
