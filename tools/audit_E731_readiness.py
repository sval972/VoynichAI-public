from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict,Counter
import sys,json,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','output_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E731_'+n+'.json')['bindings'])
table=Path('literature/raw/E729/8da2f90bee3ce1c07505fa432fc3729e3f7e02ea/vidyut-lipi/src/autogen_schemes.rs').read_text(encoding='utf8').splitlines()
ledger=load('results/E730/v2/mapping_ledger.json');mapping={}
for r in ledger['aliases']:
    m=re.fullmatch(r'\s*\(([^,]+), (".*")\),\s*',table[r['line']-1]);assert m and m[1]==r['key'] and json.loads(m[2])==r['literal']
    for target in r['SLP1_source_rows']:
        m=re.fullmatch(r'\s*\(([^,]+), (".*")\),\s*',table[target['line']-1]);assert m and m[1]==r['key'] and json.loads(m[2])==r['slp1']
    mapping.setdefault(r['literal'],[]).append(r)
def lex(text):
    pos=0;units=[];tokens=[]
    while pos<len(text):
        candidates=[text[pos:j] for j in range(pos+1,len(text)+1) if text[pos:j] in mapping]
        if not candidates:return dict(status='NOT_CONVERTIBLE',original=text,units=None,unknown_offset=pos,tokens=tokens,normalization='NONE')
        token=candidates[-1];rr=mapping[token];value=rr[0]['slp1']
        tokens.append(dict(start=pos,end=pos+len(token),literal=token,slp1=value,source_rows=[r['line'] for r in rr],kinds=sorted({r['kind'] for r in rr})));units.append(value);pos+=len(token)
    assert ''.join(t['literal'] for t in tokens)==text
    return dict(status='EXACT_LITERAL_CONVERSION',original=text,units=units,unknown_offset=None,tokens=tokens,normalization='NONE')
def parts(words):
    pp=[lex(w) for w in words];good=all(p['units'] is not None for p in pp)
    return dict(status='EXACT_LITERAL_CONVERSION' if good else 'NOT_CONVERTIBLE',parts=pp,units=sum((p['units'] for p in pp),[]) if good else None,component_unit_lengths=[len(p['units']) if p['units'] is not None else None for p in pp],component_boundaries_preserved=True)
raw=readgz('results/E723/v1/outer_token_pairs.jsonl.gz');blocks=defaultdict(list)
for r in raw:assert r['role']=='PRIOR_TRAIN';blocks[r['case'],r['block_ordinal']].append(r)
assert len(raw)==2743 and len(blocks)==534 and len({r['pair_id'] for r in raw})==2743
rows=readgz('results/E731/v1/block_readiness.jsonl.gz');assert [(r['case'],r['block_ordinal']) for r in rows]==sorted(blocks)
counts=Counter();tokens=Counter();conversion_records=0
for result in rows:
    pp=sorted(blocks[result['case'],result['block_ordinal']],key=lambda r:r['surface_index']);first=pp[0]
    assert [p['surface_index'] for p in pp]==list(range(len(pp)))
    assert result['pair_ids']==[p['pair_id'] for p in pp] and result['parent_tokens']==len(pp)
    for key in ['case','block_ordinal','source_path','source_sha256','group_id','role']:assert all(p[key]==result[key] for p in pp)
    bad=[p['pair_id'] for p in pp if p['status']!='COMPLETE_UNFLAGGED']
    stage='NOT_ALL_COMPLETE_UNFLAGGED' if bad else None
    if stage is None:
        bad=[p['pair_id'] for p in pp if p['source_layer_agreement']!='EXACT_SOURCE_LAYER_AGREEMENT'];stage='SOURCE_LAYER_MISMATCH' if bad else None
    if stage is None:
        bad=[p['pair_id'] for p in pp if not p['child_unsandhied_values'] or any(not isinstance(w,str) or not w for w in p['child_unsandhied_values']) or not isinstance(p['parent_FORM'],str) or not p['parent_FORM']];stage='EMPTY_ORACLE_COMPONENT' if bad else None
    if stage is None:
        inputs=[dict(pair_id=p['pair_id'],child_analysis_ids=p['child_analysis_ids'],child_source_line_ordinals=p['child_source_line_ordinals'],conversion=parts(p['child_unsandhied_values'])) for p in pp]
        assert result['input_conversions']==inputs;conversion_records+=len(inputs)
        bad=[p['pair_id'] for p in inputs if p['conversion']['units'] is None];stage='NOT_CONVERTIBLE_INPUT' if bad else None
    if stage is None:
        targets=[dict(pair_id=p['pair_id'],parent_source_line_ordinal=p['parent_source_line_ordinal'],conversion=lex(p['parent_FORM'])) for p in pp]
        assert result['target_conversions']==targets;conversion_records+=len(targets)
        bad=[p['pair_id'] for p in targets if p['conversion']['units'] is None];stage='NOT_CONVERTIBLE_TARGET' if bad else None
    if stage is None:
        words=[p['units'] for i in inputs for p in i['conversion']['parts']];parents=[t['conversion']['units'] for t in targets]
        source=sum(words,[]);target=sum(parents,[]);assert result['input_word_units']==words and result['target_parent_units']==parents and result['concatenated_input_units']==source and result['concatenated_target_units']==target
        stage='READY_IDENTITY' if source==target else 'READY_CHANGED';bad=[]
    assert result['disposition']==stage and result['failed_pair_ids']==bad
    counts[stage]+=1;tokens[stage]+=len(pp)
summary=load('results/E731/v1/summary.json');assert summary['disposition_blocks']==dict(counts) and summary['disposition_parent_tokens']==dict(tokens)
assert counts['READY_CHANGED']==0 and summary['R1']=='PASS' and summary['R2']=='FAIL_NEXT_COMPATIBILITY_NOT_READY' and not summary['rule_compatibility_run']
assert summary['ready_groups']==sorted({r['group_id'] for r in rows if r['disposition'].startswith('READY_')}) and load('results/E731/v1/scientific_tests.json')['all_complete']
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,pairs=2743,blocks=534,source_bound_conversion_records=conversion_records,dispositions=dict(counts),ready_changed=0,compatibility='NOT_READY_NOT_RUN',producer_block_or_lexer_helpers_imported=False,source_QA_and_boundaries_are_oracles=True,limits='Fixed retained external TRAIN blocks and literal conversion; no reconstruction-flag semantics or language/cipher rejection.')
p=Path('results/E731/v1/independent_audit.json');assert not p.exists();dump(p,out);print(out)
