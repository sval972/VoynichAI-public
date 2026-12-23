"""Backward exact recurrence and source-bound literal lexer, no producer helpers."""
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict,Counter
from functools import lru_cache
import sys,re,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','output_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E732_'+n+'.json')['bindings'])
ledger=load('results/E730/v2/mapping_ledger.json');table=Path('literature/raw/E729/8da2f90bee3ce1c07505fa432fc3729e3f7e02ea/vidyut-lipi/src/autogen_schemes.rs').read_text(encoding='utf8').splitlines();mapping={}
for r in ledger['aliases']:
    m=re.fullmatch(r'\s*\(([^,]+), (".*")\),\s*',table[r['line']-1]);assert m and m[1]==r['key'] and json.loads(m[2])==r['literal']
    for t in r['SLP1_source_rows']:
        m=re.fullmatch(r'\s*\(([^,]+), (".*")\),\s*',table[t['line']-1]);assert m and m[1]==r['key'] and json.loads(m[2])==r['slp1']
    mapping.setdefault(r['literal'],[]).append(r)
def lex(text):
    pos=0;tokens=[];units=[]
    while pos<len(text):
        hits=[text[pos:j] for j in range(pos+1,len(text)+1) if text[pos:j] in mapping]
        if not hits:return dict(status='NOT_CONVERTIBLE',original=text,units=None,unknown_offset=pos,tokens=tokens,normalization='NONE')
        token=hits[-1];rr=mapping[token];out=rr[0]['slp1'];tokens.append(dict(start=pos,end=pos+len(token),literal=token,slp1=out,source_rows=[r['line'] for r in rr],kinds=sorted({r['kind'] for r in rr})));units.append(out);pos+=len(token)
    return dict(status='EXACT_LITERAL_CONVERSION',original=text,units=units,unknown_offset=None,tokens=tokens,normalization='NONE')
def components(words):
    pp=[lex(w) for w in words];ok=all(p['units'] is not None for p in pp)
    return dict(status='EXACT_LITERAL_CONVERSION' if ok else 'NOT_CONVERTIBLE',parts=pp,units=sum((p['units'] for p in pp),[]) if ok else None,component_unit_lengths=[len(p['units']) if p['units'] is not None else None for p in pp],component_boundaries_preserved=True)
inventory=load('results/E732/v1/compiled_inventory.json');original=readgz('results/E730/v2/generated_rules.jsonl.gz')
assert inventory['rules']==[dict(id=r['id'],u=r['first'],v=r['second'],w=r['result_ascii_spaceless']) for r in original]
unit_by_key={r['key']:r['slp1'] for r in ledger['aliases']};sounds=[unit_by_key[k] for k in ledger['sound_keys']]
assert inventory['sound_order']==sounds and inventory['alphabet']==sounds+[unit_by_key[k] for k in ledger['marker_keys']]
rr=[dict(id='ID',u='',v='',w='')]+inventory['rules'];lookup={r['id']:r for r in rr}
@lru_cache(None)
def candidates(word):return [r for r in rr if len(r['u'])<=len(word) and (not r['u'] or word[len(word)-len(r['u']):]==r['u'])]
def count_and_check(words,target,answer):
    @lru_cache(None)
    def visit(j,prefix,pos):
        if j==len(words):return int(not prefix and (target is None or pos==len(target)))
        z=words[j];total=0
        for r in candidates(z):
            middle_length=len(z)-len(prefix)-len(r['u'])
            if middle_length<0:continue
            middle=z[len(prefix):len(prefix)+middle_length]
            if z!=prefix+middle+r['u']:continue
            emitted=middle+r['w']
            if target is not None and not target.startswith(emitted,pos):continue
            total+=visit(j+1,r['v'],pos+len(emitted) if target is not None else 0)
        return total
    total=visit(0,'',0)
    assert answer['status']=='EXACT' and int(answer['count'])==total and answer['states']<=10000 and answer['edges']<=100000
    assert answer['count_kind']=='LABELLED_DERIVATIONS' and answer['surface_filtered']==(target is not None)
    if target is None:assert answer['witness'] is None
    elif total:
        witness=answer['witness'];assert len(witness['rule_ids'])==len(words);prefix='';out=[]
        for j,(word,rid,emit) in enumerate(zip(words,witness['rule_ids'],witness['emissions'])):
            r=lookup[rid];n=len(word)-len(prefix)-len(r['u']);assert n>=0;middle=word[len(prefix):len(prefix)+n]
            assert word==prefix+middle+r['u'] and emit==middle+r['w'];prefix=r['v'];out.append(emit)
        assert not prefix and ''.join(out)==target==witness['output'] and witness['returned_witnesses']==1
    else:assert answer['witness'] is None
    return total
raw=readgz('results/E723/v1/outer_token_pairs.jsonl.gz');blocks=defaultdict(list)
for r in raw:assert r['role']=='PRIOR_TRAIN';blocks[r['case'],r['block_ordinal']].append(r)
old={(r['case'],r['block_ordinal']):r for r in readgz('results/E731/v1/block_readiness.jsonl.gz')};rows=readgz('results/E732/v1/block_consistency.jsonl.gz')
assert len(raw)==2743 and len(rows)==len(blocks)==534 and [(r['case'],r['block_ordinal']) for r in rows]==sorted(blocks)
counts=Counter();strata=defaultdict(Counter);changed=[];paired=[];query_count=0;witnesses=0;actual_ambiguous=0;source_ambiguous=0;largest_source=0;largest_actual=0
for row in rows:
    key=row['case'],row['block_ordinal'];pp=sorted(blocks[key],key=lambda r:r['surface_index']);prior=old[key]
    assert [r['surface_index'] for r in pp]==list(range(len(pp))) and row['pair_ids']==prior['pair_ids']==[r['pair_id'] for r in pp]
    for k in ['case','block_ordinal','group_id','source_path','source_sha256','role']:assert all(r[k]==row[k] for r in pp)
    assert row['pair_statuses']==[r['status'] for r in pp] and row['source_layer_agreements']==[r['source_layer_agreement'] for r in pp] and row['old_E731_disposition']==prior['disposition'] and row['parent_tokens']==len(pp)
    incomplete=[r['pair_id'] for r in pp if r['status']=='INCOMPLETE'];quality='INCOMPLETE' if incomplete else 'COMPLETE_FLAG_PRESENT' if any(r['status']=='COMPLETE_RECONSTRUCTION_KEY_PRESENT' for r in pp) else 'ALL_COMPLETE_UNFLAGGED'
    layer='EXACT' if all(r['source_layer_agreement']=='EXACT_SOURCE_LAYER_AGREEMENT' for r in pp) else 'MISMATCH';assert row['quality_stratum']==quality and row['source_layer_stratum']==layer
    stage='NOT_RUN_INCOMPLETE' if incomplete else None;bad=incomplete
    if stage is None:
        bad=[r['pair_id'] for r in pp if not r['child_unsandhied_values'] or any(not isinstance(w,str) or not w for w in r['child_unsandhied_values']) or not isinstance(r['parent_FORM'],str) or not r['parent_FORM']];stage='NOT_RUN_EMPTY' if bad else None
    if stage is None:
        inputs=[dict(pair_id=r['pair_id'],child_analysis_ids=r['child_analysis_ids'],child_source_line_ordinals=r['child_source_line_ordinals'],conversion=components(r['child_unsandhied_values'])) for r in pp];assert row['input_conversions']==inputs
        bad=[r['pair_id'] for r in inputs if r['conversion']['units'] is None];stage='NOT_RUN_INPUT_CONVERSION' if bad else None
    if stage is None:
        targets=[dict(pair_id=r['pair_id'],parent_source_line_ordinal=r['parent_source_line_ordinal'],conversion=lex(r['parent_FORM'])) for r in pp];assert row['target_conversions']==targets
        bad=[r['pair_id'] for r in targets if r['conversion']['units'] is None];stage='NOT_RUN_TARGET_CONVERSION' if bad else None
    if stage is None:
        words=[''.join(p['units']) for i in inputs for p in i['conversion']['parts']];parents=[''.join(t['conversion']['units']) for t in targets];target=''.join(parents)
        assert row['words']==words and row['target_parents']==parents and row['target']==target and row['identity']==(''.join(words)==target);stage='READY';bad=[]
        if prior['disposition']=='READY_IDENTITY':
            assert words==[''.join(w) for w in prior['input_word_units']] and target==''.join(prior['concatenated_target_units'])
        source_total=count_and_check(words,None,row['source_only']);actual=count_and_check(words,target,row['actual']);query_count+=2
        assert source_total>=1 and actual<=source_total;source_ambiguous+=source_total>1;actual_ambiguous+=actual>1;witnesses+=actual>0;largest_source=max(largest_source,source_total);largest_actual=max(largest_actual,actual)
        pos=next((i for i,c in enumerate(target) if c in sounds),None)
        if pos is None:
            definition=dict(status='NOT_DEFINED',position=None,original=None,replacement=None,target=None);assert row['negative']['status']=='NOT_DEFINED'
        else:
            repl=sounds[(sounds.index(target[pos])+1)%len(sounds)];wrong=target[:pos]+repl+target[pos+1:];definition=dict(status='DEFINED',position=pos,original=target[pos],replacement=repl,target=wrong)
            negative=count_and_check(words,wrong,row['negative']);query_count+=1;witnesses+=negative>0;assert negative<=source_total and len(wrong)==len(target) and wrong!=target
        assert row['negative_definition']==definition
        if not row['identity']:changed.append(row);paired.append(row) if pos is not None else None
    assert row['disposition']==stage and row['failed_pair_ids']==bad
    counts[stage]+=1;tag=quality+'|'+layer;strata[tag][stage]+=1
    if stage=='READY':
        strata[tag]['identity' if row['identity'] else 'changed']+=1
        for q in ['source_only','actual','negative']:
            strata[tag][q+'_'+row[q]['status']]+=1
            if row[q]['status']=='EXACT' and int(row[q]['count'])>0:strata[tag][q+'_compatible']+=1
summary=load('results/E732/v1/summary.json');assert summary['disposition_blocks']==dict(counts) and summary['strata']=={k:dict(v) for k,v in strata.items()}
pa=sum(int(r['actual']['count'])>0 for r in paired);pn=sum(int(r['negative']['count'])>0 for r in paired)
assert summary['ready_changed_blocks']==len(changed)==466 and summary['actual_compatible_changed']==sum(int(r['actual']['count'])>0 for r in changed)==147 and summary['paired_exact_changed']==len(paired)==466 and summary['paired_actual_compatible']==pa==147 and summary['paired_negative_compatible']==pn==0
assert summary['P2']=='PASS' and summary['P3']=='PASS' and load('results/E732/v1/scientific_tests.json')['all_complete']
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P1='PASS',blocks=534,queries=query_count,matching_witnesses_checked=witnesses,actual_ambiguous_blocks=actual_ambiguous,source_only_ambiguous_blocks=source_ambiguous,largest_source_derivation_count=str(largest_source),largest_actual_derivation_count=str(largest_actual),ready_changed=len(changed),actual_compatible_changed=pa,paired_negative_compatible=pn,censored_queries=0,producer_helpers_imported=False,all_29_prior_ready_identity_blocks_retained=True,ground_truth_accuracy_claimed=False,limits='Supplied-annotation consistency only; reconstruction contract unknown, artificial first-sound negatives, no original Rust/full splitter/native inference.')
p=Path('results/E732/v1/independent_audit.json');assert not p.exists();dump(p,out);print(out)
