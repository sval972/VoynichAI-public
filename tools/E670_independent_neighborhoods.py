"""Exhaustive literal index enumeration; no matching producer import."""
def expected(source,other):
    assert source['split']=='train' and (other is None or other['split']=='train')
    result=[];words=source['segments'];otherwords=[] if other is None else other['segments']
    for i in range(1,len(words)-1):
        if not (source['eligible'][i-1] and source['eligible'][i] and source['eligible'][i+1]):continue
        t=words[i-1:i+2]
        a=[j for j in range(1,len(words)-1) if words[j-1:j+2]==t]
        b=[j for j in range(1,len(otherwords)-1) if otherwords[j-1:j+2]==t]
        be=[j for j in b if other['eligible'][j-1:j+2]==[True,True,True]]
        mm=[] if other is None else [k for k in ['page','folio_group','locus_type','locator'] if source[k]!=other[k]]
        if other is None:s='OTHER_LOCUS_MISSING'
        elif mm:s='METADATA_MISMATCH'
        elif len(a)>1:s='BOTH_AMBIGUOUS' if len(b)>1 else 'SELF_AMBIGUOUS'
        elif len(b)>1:s='OTHER_AMBIGUOUS'
        elif len(b)==0:s='KEY_NOT_FOUND'
        elif len(be)==0:s='OTHER_WINDOW_INELIGIBLE'
        else:s='RECIPROCAL_UNIQUE_NEIGHBORHOOD_MATCH'
        result.append(dict(center_index=i,word=words[i],triple=t,self_all_positions=a,other_all_positions=b,other_eligible_positions=be,metadata_mismatch_fields=mm,status=s,other_center_index=next(iter(b)) if s=='RECIPROCAL_UNIQUE_NEIGHBORHOOD_MATCH' else None))
    return result
