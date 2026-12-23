"""Preserve and descriptively check one uploaded review; no source image access."""
from pathlib import Path
import base64, collections, hashlib, json, re, sys

ROOT=Path(__file__).resolve().parents[1]
IDS=[f'case_{i:02d}' for i in range(1,7)]
DOMAINS={
    'refused':{'yes','no'}, 'identifiable_target':{'yes','no','uncertain'},
    'whole_form_support':{'complete','incomplete','uncertain'},
    'border_ownership':{'target_print','other_print','mixed','no_visible_contact','uncertain'},
    **{side:{'yes','no','uncertain'} for side in ('left','top','right','bottom')},
}


def parse_lines(text):
    header=[]; records=[]; current=None
    for line in text.splitlines():
        if not line: continue
        if re.fullmatch(r'case_\d+',line):
            current={'case_id':line}; records.append(current); continue
        if current is None: header.append(line); continue
        key,sep,value=line.partition(':')
        if not sep or key not in {*DOMAINS,'notes'} or key in current:
            raise ValueError('unknown/duplicate case field')
        current[key]=value.removeprefix(' ') if key=='notes' else value.strip()
    if [r['case_id'] for r in records]!=IDS: raise ValueError('case IDs/order')
    for r in records:
        if set(r)!={'case_id','notes',*DOMAINS}: raise ValueError('missing field')
        if len(r['notes'])>2048: raise ValueError('long notes')
        for k,domain in DOMAINS.items():
            if r[k] and r[k] not in domain: raise ValueError('category')
    return {'header_lines':header,'cases':records}


def parse_blocks(text):
    pieces=re.split(r'(?m)^(case_[0-9]+)\r?$',text)
    if len(pieces)!=13: raise ValueError('six complete blocks required')
    records=[]
    for i in range(1,len(pieces),2):
        case=pieces[i]; body=pieces[i+1]
        pairs=re.findall(r'(?m)^([a-z_]+): ?([^\r\n]*)\r?$',body)
        lines=[v for v in body.splitlines() if v]
        if len(pairs)!=len(lines) or len(pairs)!=9 or len({k for k,v in pairs})!=9:
            raise ValueError('malformed/duplicate/missing field')
        values=dict(pairs)
        required={'refused','identifiable_target','whole_form_support','border_ownership','left','top','right','bottom','notes'}
        if values.keys()!=required: raise ValueError('wrong keys')
        for k in required-{'notes'}: values[k]=values[k].strip()
        if values['refused'] not in ('','yes','no'): raise ValueError('refusal domain')
        for k in ['identifiable_target','left','top','right','bottom']:
            if values[k] not in ('','yes','no','uncertain'): raise ValueError('yes/no/uncertain domain')
        if values['whole_form_support'] not in ('','complete','incomplete','uncertain'): raise ValueError('support domain')
        if values['border_ownership'] not in ('','target_print','other_print','mixed','no_visible_contact','uncertain'): raise ValueError('ownership domain')
        if sum(1 for _ in values['notes'])>2048: raise ValueError('notes length')
        records.append({'case_id':case,**values})
    if tuple(v['case_id'] for v in records)!=tuple(f'case_0{n}' for n in (1,2,3,4,5,6)):
        raise ValueError('case membership/order')
    return {'header_lines':[v for v in pieces[0].splitlines() if v],'cases':records}


def summarize(parsed):
    records=parsed['cases']; contradictions=[]; missing=[]
    for r in records:
        for key in DOMAINS:
            if not r[key]: missing.append([r['case_id'],key])
        sides=[r[s] for s in ('left','top','right','bottom')]
        if r['border_ownership'] in ('other_print','no_visible_contact') and 'yes' in sides:
            contradictions.append([r['case_id'],'target side contact conflicts with ownership'])
        if r['border_ownership'] in ('target_print','mixed') and sides==['no']*4:
            contradictions.append([r['case_id'],'target ownership conflicts with all sides no'])
    return {
        'real_reviewer_count':1,'case_count':len(records),
        'identifiable_target_counts':dict(collections.Counter(r['identifiable_target'] for r in records)),
        'whole_form_support_counts':dict(collections.Counter(r['whole_form_support'] for r in records)),
        'border_ownership_counts':dict(collections.Counter(r['border_ownership'] for r in records)),
        'side_contact_counts':dict(collections.Counter(r[s] for r in records for s in ('left','top','right','bottom'))),
        'refusal_counts':dict(collections.Counter(r['refused'] for r in records)),
        'missing_required_choices':missing,'internal_contradictions':contradictions,
        'strict_primary':None,'strict_primary_reason':'SECOND_DESIGNATED_REVIEW_MISSING_USER_DIRECTED_STOP; primary eligibility also unverified',
        'interpretation':'Descriptive single-reviewer observations only; no E813 regrade or independent physical truth.',
    }


def owned_checks():
    fixture='E1106 independent review\nReviewer code: A\nViewing date/session length: unknown\nBackground corrections or viewing difficulties: \nI am voluntarily returning my own assessment.\n\n'
    for name in IDS:
        fixture+=f'{name}\nrefused: no\nidentifiable_target: yes\nwhole_form_support: complete\nborder_ownership: other_print\nleft: no\ntop: no\nright: no\nbottom: no\nnotes: \n\n'
    variants={
        'valid':fixture,'crlf':fixture.replace('\n','\r\n'),
        'uncertainty':fixture.replace('whole_form_support: complete','whole_form_support: uncertain',1),
        'blank_choice':fixture.replace('left: no','left: ',1),
        'refusal':fixture.replace('refused: no','refused: yes',1),
        'unicode_notes':fixture.replace('notes: ','notes: заметка 😀',1),
    }
    passed=[]
    for name,v in variants.items():
        a=parse_lines(v); b=parse_blocks(v); assert a==b; passed.append(name)
    assert summarize(parse_lines(variants['blank_choice']))['missing_required_choices']==[['case_01','left']]
    bad={
        'duplicate_case':fixture.replace('case_02','case_01'),
        'extra_case':fixture+'case_07\n',
        'duplicate_key':fixture.replace('left: no','left: no\nleft: no',1),
        'missing_key':fixture.replace('left: no\n','',1),
        'invalid_category':fixture.replace('left: no','left: maybe',1),
        'overlong_note':fixture.replace('notes: ','notes: '+'x'*2049,1),
        'trailing_unparsed_text':fixture+'unexpected text\n',
    }
    for name,v in bad.items():
        for fn in (parse_lines,parse_blocks):
            try: fn(v)
            except ValueError: pass
            else: raise AssertionError((name,fn.__name__))
        passed.append(name)
    conflict=parse_lines(fixture.replace('left: no','left: yes',1))
    assert len(summarize(conflict)['internal_contradictions'])==1
    passed.append('ownership_side_inconsistency_retained')
    return {'status':'PASS_OWNED_FIXTURES','paired_cases':passed,'count':len(passed),
            'limits':'Two implementations by one preparer; shared runtime/basic text conventions, not independent human validation.'}


def actual():
    folder=ROOT/'results/E1106/received/A/v1'
    checks=owned_checks()
    archive=json.loads((folder/'original_bytes_archive.json').read_text(encoding='utf8'))
    raw=(folder/'first_submission.txt').read_bytes()
    if raw!=base64.b64decode(archive['content']) or hashlib.sha256(raw).hexdigest()!=archive['sha256']:
        raise ValueError('original response bytes changed')
    text=raw.decode('utf8')
    a=parse_lines(text); b=parse_blocks(text)
    if a!=b or a['header_lines'].count('Reviewer code: A')!=1: raise ValueError('whole parser/identity disagreement')
    summary=summarize(a)
    payloads={'parser_owned_checks.json':checks,'parsed_A.json':a,
              'single_review_summary.json':summary,
              'independent_parse_check.json':{'status':'PASS_ALL_FIELDS_EQUAL','source_sha256':archive['sha256'],'source_bytes':len(raw),'case_count':6,'field_count_per_case':9,'new_source_image_views':0}}
    for name,data in payloads.items():
        with (folder/name).open('x',encoding='utf8') as f: json.dump(data,f,indent=2,ensure_ascii=True);f.write('\n')
    print(json.dumps({'owned_checks':checks['count'],**summary}))


if __name__=='__main__':
    if sys.argv[1:]!=['actual']: raise SystemExit('explicit actual only')
    actual()
