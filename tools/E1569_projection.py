"""Match pinned canonical TRAIN conversions to unchanged EVA word identities."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
import json,re
from tools import E1504 as observation

NAMES=('ZL_EVA','IT_EVA');SOURCE_INFO={'ZL':('Eva-','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),'IT':('EvaT','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5')}
POLICIES={'strict-v1','uncertain-split-v1','uncertain-join-v1'}


def unit_count(token,units,spans,audit):
    assert isinstance(token,str) and token and isinstance(units,list) and units and isinstance(spans,list) and len(spans)==len(units)
    cursor=0;count=0
    for code,span in zip(units,spans,strict=True):
        assert isinstance(code,str) and re.fullmatch('[A-Z][1-9a-z]',code) and span['code']==code
        assert type(span['start']) is int and type(span['end']) is int and span['start']==cursor and cursor<span['end']<=len(token) and type(span['rule_line']) is int and span['rule_line']>0
        cursor=span['end'];count+=1
    assert cursor==len(token)
    return count if audit else len(units)


def build(originals,converted,split,folds,audit,budget,check_shape=True):
    selected={n:{} for n in NAMES};policy_counts=Counter();unit_by_word={n:{} for n in NAMES};source_records=0
    for line in converted.splitlines():
        if not line.strip():continue
        budget();r=json.loads(line);source_records+=1;source=r['source'];assert source in SOURCE_INFO and r['alphabet']==SOURCE_INFO[source][0] and r['source_sha256']==SOURCE_INFO[source][1] and r['split']=='train' and split[r['folio_group']]['split']=='train' and r['fold']==folds[r['folio_group']]
        ss,policy=r['view'].split('|');assert ss==source and policy in POLICIES;policy_counts[r['view']]+=1
        if policy!='strict-v1':continue
        name=source+'_EVA';locus=r['locus_id'];page=locus.rsplit('.',1)[0];assert page in split[r['folio_group']]['pages'] and locus not in selected[name]
        assert r['span_coordinates']=='policy-normalized token codepoint offsets' and type(r['source_line_start']) is int and type(r['source_line_end']) is int and 0<r['source_line_start']<=r['source_line_end']
        assert len(r['tokens'])==len(r['units'])==len(r['spans']) and len(r['tokens'])>=3
        tokens=r['tokens'][1:];units=r['units'][1:];spans=r['spans'][1:];counts=[];digests=[]
        for token,uu,sp in zip(tokens,units,spans,strict=True):
            count=unit_count(token,uu,sp,audit);h=sha256(token.encode()).hexdigest();value=tuple(uu)
            assert unit_by_word[name].setdefault(h,value)==value,'INCONSISTENT_CANONICAL_SEQUENCE';counts.append(count);digests.append(h)
        selected[name][locus]=dict(group=r['folio_group'],page=page,fold=r['fold'],tokens=tokens,word_digests=digests,unit_counts=counts,tail_digest=sha256(observation.encode(tokens)).hexdigest(),conversion_identity={k:r[k] for k in ('view','source','source_sha256','alphabet','split','locus_id','folio_group','fold','source_line_start','source_line_end','span_coordinates')},canonical_units_sha256=sha256(observation.encode(units)).hexdigest(),canonical_spans_sha256=sha256(observation.encode(spans)).hexdigest())
    if check_shape:
        assert source_records==7834 and policy_counts=={'ZL|strict-v1':682,'ZL|uncertain-split-v1':1216,'ZL|uncertain-join-v1':1211,'IT|strict-v1':1575,'IT|uncertain-split-v1':1575,'IT|uncertain-join-v1':1575}
    ready={'JOINT':{},'STA_ONLY':{}};certificates={};old_expected={}
    for name in NAMES:
        old=originals[name]
        assert name in NAMES and len(old['rows'])==len(old['expected_rows']);features=old['features'];flags=[f['flags'] for f in features];assert all(type(f['length']) is int and f['length']>0 and type(f['flags']) is int and 0<=f['flags']<4 for f in features);seen=set();seen_indices=set();slen={};per_row=[];rows={'JOINT':[],'STA_ONLY':[]};old_expected[name]={}
        for row,e in zip(old['rows'],old['expected_rows'],strict=True):
            budget();locus=row['locus'];assert locus not in seen and row['source_index'] not in seen_indices;seen.add(locus);seen_indices.add(row['source_index']);assert split[row['group']]['split']=='train' and row['page'] in split[row['group']]['pages'] and row['fold']==folds[row['group']]
            c=selected[name][locus];assert (c['group'],c['page'],c['fold'])==(row['group'],row['page'],row['fold']) and c['tail_digest']==row['tail_digest'];assert len(row['states'])==len(c['tokens']) and row['lengths']==list(map(len,c['tokens']))
            assert [features[i]['word_digest'] for i in row['states']]==c['word_digests'] and [features[i]['length'] for i in row['states']]==row['lengths']
            assert list(observation.core.expected(row,flags,audit))==list(map(F,e));old_expected[name][locus]=e
            for i,k in zip(row['states'],c['unit_counts'],strict=True):assert slen.setdefault(i,k)==k
            rows['JOINT'].append(row|dict(lengths=list(zip(row['lengths'],c['unit_counts'],strict=True))));rows['STA_ONLY'].append(row|dict(lengths=c['unit_counts']))
            per_row.append({k:row[k] for k in ('source_index','locus','page','group','fold','tail_digest')}|{k:c[k] for k in ('conversion_identity','unit_counts','canonical_units_sha256','canonical_spans_sha256')})
        assert seen==set(selected[name]) and set(slen)==set(range(len(features)))
        for condition in ready:
            ff=[f|dict(length=(f['length'],slen[i]) if condition=='JOINT' else slen[i]) for i,f in enumerate(features)];support=observation.core.support(rows[condition],flags,audit);support.update(lines=len(rows[condition]),groups=len({r['group'] for r in rows[condition]}),tail_words=sum(len(r['states']) for r in rows[condition]),word_types=len(features));support['passes']=support['opportunities']>=100 and support['opportunity_groups']>=20 and support['mobile_lines']>=30 and support['mobile_groups']>=10;ready[condition][name]=dict(rows=rows[condition],flags=flags,features=ff,support=support)
        if check_shape:assert (len(per_row),sum(len(r['states']) for r in rows['JOINT']),ready['JOINT'][name]['support']['groups'])=={'ZL_EVA':(682,5000,43),'IT_EVA':(1575,12676,45)}[name]
        certificates[name]=dict(rows=per_row,word_unit_counts={features[i]['word_digest']:slen[i] for i in sorted(slen)},all_word_ids_and_qy_flags_unchanged=True,actual_MSword1_unused_for_scored_features=True)
    return dict(ready=ready,certificates=certificates,old_expected=old_expected,converted_policy_rows=dict(policy_counts),converted_total_rows=source_records,strict_rows=sum(len(x) for x in selected.values()))
