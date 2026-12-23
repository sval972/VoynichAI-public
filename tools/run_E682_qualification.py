from pathlib import Path
import sys,unittest,random,collections
sys.path.insert(0,str(Path.cwd()))
from src.corpus.caption_instruction_channel import observe_cell
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E682_code_freeze.json')['bindings']);suite=unittest.defaultTestLoader.discover('tests',pattern='test_caption_instruction_channel.py');assert suite.countTestCases()==18;assert unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();rng=random.Random(682);cases=[];counts=collections.Counter()
for i in range(2048):
    records=[]
    for j in range(rng.randrange(1,5)):
        s=dict(text_render_mode=rng.choice([0,0,0,1,3]),fill_alpha=rng.choice([1,1,1,0,.5]),transparency_qualified=rng.choice([True,True,False]),blend=rng.choice(['Normal','Normal','Multiply']),softmask=rng.choice(['None','/None','UNKNOWN']),fill=rng.choice([['GRAY',[0]],['GRAY',[1]],['RGB',[0,0,0]],['RGB',[1,1,1]],['GRAY',[.5]],['GRAY',[.0001]],['RGB',[1,0,0]]]))
        texts=[rng.choice(['A','Ä',' ','B','|',None]) for k in range(rng.randrange(1,3))];records.append(dict(operation_index=j,paint_state=s,original_operator=dict(pieces=[dict(kind='STRING',font_decoded_label=t) for t in texts])))
    expected=rng.choice(['A','Ä','AB','','B','Ä |']);observed=observe_cell(records,expected);classes=[];black='';white='';alltext='';unknown=[];all_decoded=True
    for rr in records:
        s=rr['paint_state'];parts=[p['font_decoded_label'] for p in rr['original_operator']['pieces']];decoded=all(t is not None for t in parts);valid=s['text_render_mode']==0 and s['fill_alpha']==1 and s['transparency_qualified'] and s['blend']=='Normal' and s['softmask'] in ['None','/None'] and decoded;col=s['fill'];ch='BLACK_FILL_INSTRUCTION' if valid and col in [['GRAY',[0]],['RGB',[0,0,0]]] else 'WHITE_FILL_INSTRUCTION' if valid and col in [['GRAY',[1]],['RGB',[1,1,1]]] else 'OTHER_OR_UNQUALIFIED';text=''.join(parts) if decoded else None;classes.append(dict(operation_index=rr['operation_index'],channel=ch,font_decoded_text=text));all_decoded&=decoded
        if decoded:alltext+=text
        if ch=='BLACK_FILL_INSTRUCTION':black+=text
        elif ch=='WHITE_FILL_INSTRUCTION':white+=text
        else:unknown.append(rr['operation_index'])
    normalize=lambda s:''.join(s.split());assert observed['classified_operations']==classes and observed['black_instruction_text']==black.strip() and observed['white_instruction_text']==white.strip() and observed['all_extracted_text']==(alltext.strip() if all_decoded else None);assert observed['unqualified_operation_indices']==unknown;assert observed['black_caption_matches']==(not unknown and normalize(black)==normalize(expected));assert observed['strict_all_text_matches']==(all_decoded and normalize(alltext)==normalize(expected));counts['QUALIFIED' if observed['black_caption_matches'] else 'WITHHELD']+=1;cases.append(dict(case=i,records=records,expected_label=expected,observation=observed))
out=Path('results/E682/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);savegz(out/'all_cases.jsonl.gz',cases);dump(out/'summary.json',dict(all_complete=True,fixtures=18,cases=2048,statuses=dict(counts),no_source_or_answer_values_used=True));print(dict(fixtures=18,cases=2048))
