"""Restricted symbolic model; no image or spelling-to-sound procedure."""
SLOTS={'a':(1,'left','lower'),'e':(2,'left','middle'),'i':(3,'left','upper'),'o':(4,'right','upper'),'u':(5,'right','middle')}
RULES=['W12_INITIAL_SIZE','W14_CVC','W12_SLOT','W15_LIGHT_TOUCH','W16_EXCEPTION_EXCLUSION']

def derive(x):
    if type(x) is not dict or set(x)!={'id','initial','vowel','final','mode'}:raise ValueError('input schema')
    if x['initial']!='M' or x['final']!='r' or x['vowel'] not in ['e','o'] or x['mode']!='GENERAL_CVC' or x['id']!='M_'+x['vowel']+'_r':raise ValueError('unsupported restricted class')
    slot,side,level=SLOTS[x['vowel']]
    graph=dict(mode='GENERAL_CVC',nodes=[dict(id='initial',symbol='M',quantity='great',shape='open_up_cup'),dict(id='final',symbol='r',quantity='small',shape='horizontal_bar')],attachments=[dict(source='final',target='initial',kind='affix',side=side,level=level,slot=slot,join='light_touch')],explicit_vowel_signs=0)
    return dict(case_id=x['id'],input=dict(x),graph=graph,steps=[dict(rule=k,source_PDF_page=page) for k,page in zip(RULES,[12,14,12,15,16])],exception_applied=False,canonical_strokes=False,spelling_parser=False)

def erase_position(graph):
    # Explicitly retain all components and nonpositional relations; erase only slot/side/level.
    return dict(mode=graph['mode'],nodes=graph['nodes'],attachments=[{k:v for k,v in a.items() if k not in ['side','level','slot']} for a in graph['attachments']],explicit_vowel_signs=graph['explicit_vowel_signs'])
