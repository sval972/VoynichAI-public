"""Separate exact premise and finite functional-relation check; no producer import."""
def source_rows(o):
    if not isinstance(o,dict) or type(o.get('PDF_page')) is not int or o['PDF_page']!=25 or o.get('view_status')!='COMPLETE' or not isinstance(o.get('visible_literals'),list):raise ValueError('source record')
    expected=[('SOURCE_UI_U_DOMINANT_CASE','When in ui, the sounde of u, is more heard then i. ui is a Diphthong, as in these wordes; suite, fruite.','u',[('suite',1),('fruite',2)]),('SOURCE_UI_I_DOMINANT_CASE','But when the sound of i is chiefest, u is a Liquid, as in the wordes; Build, guile.','i',[('Build',1),('guile',1)])]
    rows=[]
    for kind,text,value,words in expected:
        matches=[i for i,a in enumerate(o['visible_literals']) if a.get('role')==kind]
        if len(matches)!=1:raise ValueError('missing or duplicate premise')
        index=matches[0];anchor=o['visible_literals'][index]
        if anchor.get('text')!=text or anchor.get('confidence')!='HIGH':raise ValueError('changed premise')
        for word,start in words:rows.append({'word':word,'cluster':word[start:start+2],'span':[start,start+2],'required_vowel':value,'literal_index':index})
    return rows

def derive(rows):
    groups={}
    for r in rows:groups.setdefault(r['cluster'],set()).add(r['required_vowel'])
    functional=all(len(v)==1 for v in groups.values());pair=None
    if not functional:
        hits=[(a,b) for a in range(len(rows)) for b in range(a+1,len(rows)) if rows[a]['cluster']==rows[b]['cluster'] and rows[a]['required_vowel']!=rows[b]['required_vowel']]
        a,b=hits[0];pair={'left_case':a,'right_case':b,'shared_key':rows[a]['cluster'],'left_value':rows[a]['required_vowel'],'right_value':rows[b]['required_vowel']}
    values=[r['required_vowel'] for r in rows]
    return {'cases':rows,'distinct_input_keys':len(groups),'distinct_required_outputs':len(set(values)),'cluster_only_function_possible':functional,'conflicting_pair':pair,'constant_scores':{'constant_u':values.count('u'),'constant_i':values.count('i'),'any_other_constant':0},'scope':'KNOWN_SOURCE_PREMISES_NOT_NEW_WORD_PREDICTION'}

def strict(a,b):
    if type(a)!=type(b):return False
    if isinstance(a,dict):return a.keys()==b.keys() and all(strict(a[k],b[k]) for k in a)
    if isinstance(a,list):return len(a)==len(b) and all(strict(x,y) for x,y in zip(a,b))
    return a==b

def check(v,o):
    try:return strict(v,derive(source_rows(o)))
    except (ValueError,KeyError,TypeError,IndexError):return False
