"""Fixed full-field omissions in an authored summary, never source excerpts."""
import json,re
def field(value,cap):
    text=json.dumps(value,ensure_ascii=True,allow_nan=False,separators=(',',':'))
    return {'canonical_JSON':text}if len(text)<=cap else{'omitted':'WHOLE_FIELD_RENDER_LIMIT_RAW_RETAINED'}
def render(a):
    s={k:a.get(k)for k in ['P0','P1','prediction_pass','retained_entity_bytes','all_owned_children_ended','no_book_image_model_or_native_admission']}
    s['gates']=a.get('gates');m=a.get('metadata')
    if m is None:s['metadata']=None
    else:
        rows=[]
        limits={'title':256,'creator':128,'year':32,'date':64,'volume':128,'collection':128,'mediatype':32}
        for row in m['records']:
            ident=row['identifier']
            safe=type(ident)is str and re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]{0,99}',ident)is not None
            v=dict(index=row['index'],identifier=ident if safe else None,reason=row['reason'])
            v['metadata']={k:field(row['metadata'].get(k),cap)for k,cap in limits.items()}if row['metadata']is not None else None
            rows.append(v)
        s['metadata']=dict(numFound_source_assertion=m['numFound_source_assertion'],
            selected_identifier=m['selected_identifier'],eligible_unique_identifiers=m['eligible_unique_identifiers'],records=rows,
            source_independence_edition_labels_and_model_overlap='UNKNOWN',
            renderer_whole_field_caps_fixed_before_GET=True)
    text=json.dumps(s,ensure_ascii=True,indent=2)+'\n'
    if len(text)>24000:raise ValueError('original summary cap; do not shorten or rerender')
    return text
