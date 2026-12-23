"""Explicit character-homomorphic development answer views, never raw edits."""
import unicodedata
FOLD={**{chr(i):chr(i+32) for i in range(65,91)},'Ä':'ä','Ö':'ö','Ü':'ü'}
VIEWS=('NONLAYOUT_LITERAL_V1','LETTER_LITERAL_FOLD_V1')
def project_character(c,view):
    if not isinstance(c,str) or len(c)!=1 or view not in VIEWS:raise ValueError('One literal codepoint and declared view required')
    if view==VIEWS[0]:return '' if c.isspace() else c
    return FOLD.get(c,c) if unicodedata.category(c).startswith('L') else ''
def project_string(text,view):return ''.join(project_character(c,view) for c in text)
def project_answer_line(row,view):
    if row['source_role']!='TRUTH_ONLY_DEVELOPMENT':raise ValueError('Exposed development answer row required')
    offset=row['start_byte'];ledger=[]
    for i,c in enumerate(row['raw_utf8_text']):
        end=offset+len(c.encode('utf8'));out=project_character(c,view);ledger.append(dict(codepoint_index=i,start_byte=offset,end_byte=end,raw_character=c,projected_text=out,action='DELETE' if not out else 'KEEP' if out==c else 'FOLD'));offset=end
    if offset!=row['end_byte']:raise ValueError('Raw source interval mismatch')
    return dict(view=view,source_line_index=row['line_index'],source_start_byte=row['start_byte'],source_end_byte=row['end_byte'],projected_text=''.join(x['projected_text'] for x in ledger),character_ledger=ledger)
