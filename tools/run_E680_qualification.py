from pathlib import Path
import sys,unittest,random,collections,copy
sys.path.insert(0,str(Path.cwd()))
from src.corpus.published_table_bridge import join_supplied_tables
from src.corpus.supplied_alias_extension import extend_unmapped
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E680_code_freeze.json')['bindings']);suite=unittest.defaultTestLoader.discover('tests',pattern='test_supplied_alias_extension.py');assert suite.countTestCases()==12;assert unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();rng=random.Random(680);cases=[];counts=collections.Counter()
for i in range(1024):
    def g(font,code):return dict(font_object=[font,0],encoded_hex=code,source_reference=dict(page=3,operation=i))
    a=g(25,'61');b=g(84,'0061');canon=dict(commands=[['moveTo',[[[i,1000],[1,1]]]]],advance=[1,2],left_side_bearing=[0,1],pdf_width=[500,1],nonempty=True);units=[dict(**x,mapping=dict(status='QUALIFIED'),canonical=copy.deepcopy(canon)) for x in [a,b]];proofs=[dict(a=dict(font_object=a['font_object'],encoded_hex=a['encoded_hex']),b=dict(font_object=b['font_object'],encoded_hex=b['encoded_hex']),status='QUALIFIED_IDENTICAL_PROGRAM_OUTLINE_METRICS')];mode=i%5
    if mode==1:units[0]['canonical']['nonempty']=False
    elif mode==2:units[0]['canonical']['advance']=[3,4]
    elif mode==3:proofs[0]['status']='UNKNOWN'
    verified=rng.choice([True,False]);value=rng.choice(['U','Ä','SCH']);rows=[dict(row=1,label_verified=verified,value=dict(kind='LETTER_OR_CHUNK',alternatives=[value]),glyph_candidates=[b])];chosen=rng.choice([a,g(25,'62'),g(26,'61')]);pairs=[dict(pair_id='new',code_label='new',glyph_candidates=[chosen],uncertified_label_or_glyph=False),dict(pair_id='old',code_label='old',glyph_candidates=[b],uncertified_label_or_glyph=False)];base=join_supplied_tables(pairs,rows);original=copy.deepcopy(base)
    try:result=extend_unmapped(base,rows,proofs,units);error=None
    except ValueError as e:result=None;error=str(e)
    assert base==original
    if mode in [1,2,3]:assert error is not None;outcome='REJECTED_UNQUALIFIED_PROOF'
    else:
        assert error is None;expected=verified and chosen['font_object']==a['font_object'] and chosen['encoded_hex']==a['encoded_hex'];assert (result['changed_source_pair_ids']==['new'])==expected;assert result['entries'][1]==base['entries'][1]
        if expected:assert result['entries'][0]['supplied_values'][0]['value']==value and result['entries'][0]['supplied_values'][0]['documentary_alias_indices']==[0]
        else:assert result['entries']==base['entries']
        outcome='EXTENDED' if expected else 'UNCHANGED'
    counts[outcome]+=1;cases.append(dict(case=i,base=base,key_rows=rows,aliases=proofs,units=units,result=result,error=error,expected_status=outcome))
out=Path('results/E680/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);savegz(out/'all_cases.jsonl.gz',cases);dump(out/'summary.json',dict(all_complete=True,fixtures=12,cases=1024,statuses=dict(counts),no_actual_source_key_or_answers_used=True));print(dict(fixtures=12,cases=1024,counts=dict(counts)))
