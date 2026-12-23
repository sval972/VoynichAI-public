"""Finite source-premise certificate; no inferred pronunciation or physical sign."""
TEXTS={
 'SOURCE_UI_U_DOMINANT_CASE':'When in ui, the sounde of u, is more heard then i. ui is a Diphthong, as in these wordes; suite, fruite.',
 'SOURCE_UI_I_DOMINANT_CASE':'But when the sound of i is chiefest, u is a Liquid, as in the wordes; Build, guile.'}

def cases(o):
    if type(o)!=dict or type(o.get('PDF_page'))!=int or o['PDF_page']!=25 or o.get('view_status')!='COMPLETE' or type(o.get('visible_literals'))!=list:raise ValueError('source')
    result=[]
    for role,vowel in [('SOURCE_UI_U_DOMINANT_CASE','u'),('SOURCE_UI_I_DOMINANT_CASE','i')]:
        found=[(i,x) for i,x in enumerate(o['visible_literals']) if x.get('role')==role]
        if len(found)!=1:raise ValueError('unique premise')
        i,x=found[0]
        if x.get('confidence')!='HIGH' or x.get('text')!=TEXTS[role]:raise ValueError('exact HIGH premise')
        for word in x['text'].split('wordes; ')[1][:-1].split(', '):
            at=word.find('ui')
            if at<0 or word.count('ui')!=1:raise ValueError('explicit cluster span')
            result.append(dict(word=word,cluster='ui',span=[at,at+2],required_vowel=vowel,literal_index=i))
    return result

def certificate(rows):
    if type(rows)!=list or not rows:raise ValueError('rows')
    for r in rows:
        if type(r)!=dict or set(r)!={'word','cluster','span','required_vowel','literal_index'} or type(r['word'])!=str or r['cluster']!='ui' or r['required_vowel'] not in ['u','i'] or type(r['literal_index'])!=int:raise ValueError('case')
        s=r['span']
        if type(s)!=list or len(s)!=2 or any(type(i)!=int for i in s) or not 0<=s[0]<s[1]<=len(r['word']) or r['word'][s[0]:s[1]]!='ui':raise ValueError('span')
    proof=None
    for i,a in enumerate(rows):
        for j,b in enumerate(rows[i+1:],i+1):
            if a['cluster']==b['cluster'] and a['required_vowel']!=b['required_vowel']:
                proof=dict(left_case=i,right_case=j,shared_key=a['cluster'],left_value=a['required_vowel'],right_value=b['required_vowel']);break
        if proof:break
    return dict(cases=rows,distinct_input_keys=len({r['cluster'] for r in rows}),distinct_required_outputs=len({r['required_vowel'] for r in rows}),cluster_only_function_possible=proof is None,conflicting_pair=proof,constant_scores=dict(constant_u=sum(r['required_vowel']=='u' for r in rows),constant_i=sum(r['required_vowel']=='i' for r in rows),any_other_constant=0),scope='KNOWN_SOURCE_PREMISES_NOT_NEW_WORD_PREDICTION')

def output(o):return certificate(cases(o))
