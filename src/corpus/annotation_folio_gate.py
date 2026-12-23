"""Image identity metadata gate, never permission to treat labels as truth."""
import re

def _page(label):
    if type(label) is not str or not re.fullmatch(r'f?[1-9][0-9]*[rv](?:[1-9][0-9]*)?',label):return None
    return label if label.startswith('f') else 'f'+label

def classify(metadata,split):
    result=dict(status='NOT_READY_METADATA',page=None,folio_group=None,split=None,source_metadata=metadata,not_pixel_or_coordinate_verification=True)
    if any(metadata.get(c) is None or not re.fullmatch('[1-9][0-9]*',metadata[c]) for c in ['id','width','height']):return dict(result,reason='MISSING_OR_NONPOSITIVE_ID_DIMENSIONS')
    labels=[];locus=metadata.get('locus')
    if locus:
        p=_page(locus)
        if p is None:return dict(result,reason='UNSUPPORTED_LOCUS')
        labels.append(p)
    number=metadata.get('folio_number');side=metadata.get('folio_side')
    if number or side:
        if not number or side not in ['r','v'] or not re.fullmatch('f?[1-9][0-9]*',number):return dict(result,reason='UNSUPPORTED_OR_INCOMPLETE_NUMBER_SIDE')
        labels.append((number if number.startswith('f') else 'f'+number)+side)
    if not labels:return dict(result,reason='NO_EXPLICIT_IDENTITY')
    if len(set(labels))!=1:return dict(result,reason='CONFLICTING_IDENTITY_FIELDS')
    page=labels[0];matches=[g for g,v in split.items() if page in v['pages']]
    if len(matches)!=1:return dict(result,page=page,reason='UNKNOWN_OR_AMBIGUOUS_PAGE')
    group=matches[0];role=split[group]['split'];status='TRAIN_METADATA_CANDIDATE' if role=='train' else 'PROTECTED_METADATA_ONLY' if role in ['validation','test'] else 'NOT_READY_METADATA'
    return dict(result,status=status,page=page,folio_group=group,split=role,reason='EXACT_EXISTING_SPLIT_LOOKUP')
