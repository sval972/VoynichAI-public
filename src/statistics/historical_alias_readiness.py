"""Conservative source readiness; does not silently select an expansion or train a model."""
from collections import Counter,defaultdict
from itertools import combinations

def overlap_witnesses(a,b):
    rows=[]
    if a==b:rows.append(dict(kind='IDENTICAL_IMAGE',left=a,right=b,overlap=a))
    for left,right in ((a,b),(b,a)):
        if left!=right and left in right:rows.append(dict(kind='CONTAINED_IMAGE',left=left,right=right,overlap=left))
    for left,right in ((a,a),(a,b),(b,a),(b,b)):
        for k in range(1,min(len(left),len(right))):
            if left[-k:]==right[:k]:rows.append(dict(kind='PROPER_SUFFIX_PREFIX',left=left,right=right,overlap=left[-k:]))
    return rows

def reconstruct(record):
    outside=record['outside_chunks'];spans=record['spans']
    if len(outside)!=len(spans)+1:raise ValueError('outside/span count mismatch')
    forms=[]
    for level in ('facs','dipl'):
        parts=[outside[0]]
        for i,span in enumerate(spans):
            text=span[level]['text']
            if not text:raise ValueError('empty aligned marker')
            parts.extend((text,outside[i+1]))
        value=''.join(parts)
        if value!=record[level]:raise ValueError('source reconstruction mismatch')
        forms.append(value)
    return tuple(forms)

def assess(records):
    accepted=[r for r in records if r['status']=='accepted'];stats={};raw_chars=Counter();expanded_chars=Counter();accepted_ids=[]
    for record in accepted:
        raw,expanded=reconstruct(record);raw_chars.update(raw);expanded_chars.update(expanded);accepted_ids.append(record['record_id'])
        for span in record['spans']:
            sign=span['facs']['text'];target=span['dipl']['text']
            if sign not in stats:stats[sign]=dict(expansions=Counter(),words=set(),pages=set(),records=set(),whole_word_occurrences=0)
            s=stats[sign];s['expansions'][target]+=1;s['words'].add(raw)
            if record['page_event_path'] is not None:s['pages'].add(record['page_event_path'])
            s['records'].add(record['record_id']);s['whole_word_occurrences']+=raw==sign and len(record['spans'])==1
    single_markers={s for s in stats if len(s)==1};families=[]
    for sign,s in sorted(stats.items()):
        expansions=dict(sorted(s['expansions'].items()));target=next(iter(expansions)) if len(expansions)==1 else None;occurrences=sum(expansions.values());failed=[]
        if len(sign)!=1:failed.append('MULTI_CODEPOINT_SIGN')
        if len(expansions)!=1:failed.append('MULTIPLE_EXPANSIONS')
        if target is not None and len(target)<2:failed.append('NOT_SHORTENING')
        if target is not None and any(c in single_markers for c in target):failed.append('MARKER_IN_EXPANSION')
        if len(sign)==1 and expanded_chars[sign]:failed.append('ALIAS_PRESENT_IN_EXPANDED_SOURCE')
        if len(sign)==1 and raw_chars[sign]!=occurrences:failed.append('UNMARKED_OR_COMPOSITE_SURFACE_OCCURRENCES')
        if occurrences<100:failed.append('FEWER_THAN_100_SPANS')
        if len(s['pages'])<3:failed.append('FEWER_THAN_3_PAGE_EVENTS')
        if len(s['words'])<10:failed.append('FEWER_THAN_10_CARRIER_WORD_TYPES')
        families.append(dict(sign=sign,codepoints=[f'U+{ord(c):04X}' for c in sign],expansions=expansions,single_expansion=target,span_occurrences=occurrences,carrier_word_types=len(s['words']),page_events=len(s['pages']),record_ids=sorted(s['records']),page_event_paths=sorted(s['pages']),whole_word_occurrences=s['whole_word_occurrences'],raw_alias_character_occurrences=raw_chars[sign] if len(sign)==1 else None,expanded_alias_character_occurrences=expanded_chars[sign] if len(sign)==1 else None,failed_conditions=failed,eligible=not failed))
    eligible=[r for r in families if r['eligible']];pairs=[]
    for a,b in combinations(eligible,2):
        overlaps=overlap_witnesses(a['single_expansion'],b['single_expansion']);pairs.append(dict(signs=[a['sign'],b['sign']],expansions=[a['single_expansion'],b['single_expansion']],combined_span_occurrences=a['span_occurrences']+b['span_occurrences'],overlap_witnesses=overlaps,eligible=not overlaps))
    qualified=sorted((p for p in pairs if p['eligible']),key=lambda p:(-p['combined_span_occurrences'],p['signs']));chosen=qualified[0] if qualified else None;decisions=[];selected=[]
    mapping=dict(zip(chosen['signs'],chosen['expansions'])) if chosen else {}
    for record in records:
        if record['status']!='accepted':reason='ORIGINAL_E013_EXCLUSION'
        elif not chosen:reason='NO_QUALIFYING_PAIR'
        elif any(s['facs']['text'] not in mapping for s in record['spans']):reason='OTHER_MARKED_FAMILY'
        elif ''.join(mapping.get(c,c) for c in record['facs'])!=record['dipl']:reason='GLOBAL_EXPANSION_MISMATCH'
        else:reason=None;selected.append(record)
        decisions.append(dict(record_id=record['record_id'],source_path=record['source_path'],byte_start=record['byte_start'],byte_end=record['byte_end'],page_event_path=record['page_event_path'],original_status=record['status'],excluded_reason=reason,eligible=reason is None))
    support=dict(eligible_records=len(selected),changed_records=sum(bool(r['spans']) for r in selected),page_events=len({r['page_event_path'] for r in selected if r['page_event_path'] is not None}));ready=chosen is not None and support['eligible_records']>=1000 and support['changed_records']>=200 and support['page_events']>=5
    predictions=dict(at_least_two_eligible_families=len(eligible)>=2,at_least_one_overlap_safe_pair=bool(qualified),chosen_pair_predictive_support_ready=ready)
    return dict(families=families,pairs=pairs,chosen_pair=chosen,record_decisions=decisions,support=support,predictions=predictions,joint_readiness_pass=all(predictions.values()),original_records=len(records),accepted_records=len(accepted),marked_spans=sum(sum(s['expansions'].values()) for s in stats.values()),unique_signs=len(stats),unique_sign_expansion_pairs=sum(len(s['expansions']) for s in stats.values()),ambiguous_signs=sum(len(s['expansions'])>1 for s in stats.values()),no_model_fit_or_historical_reading_adoption=True)
