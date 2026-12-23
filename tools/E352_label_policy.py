import re
from tools.E351_label_readiness import ALLOWED_PAGES
CLOCK=re.compile(r'!((?:0?[1-9])|1[0-2]):([0-5][0-9])\Z')
def readiness(row):
    if row['split']!='train' or row['page'] not in ALLOWED_PAGES or row['folio_group'] not in ('f71','f72'): raise ValueError('Unselected/protected input')
    reasons=[]
    if row['alphabet'] not in ('Eva-','EvaT'): reasons.append('unsupported_alphabet')
    if row['invalid_locus'] or row['locator']=='!': reasons.append('invalid_locus')
    if row['locator'] not in ('@','+','*','=','&','~','/'): reasons.append('undocumented_locator')
    if row['locus_type']!='Lz': reasons.append('not_Lz')
    if row['flags']: reasons.append('parser_flags')
    if any(CLOCK.fullmatch(c) is None for c in row['inline_annotations']): reasons.append('unapproved_comment')
    if row['strict_tokens'] is None or not row['strict_tokens']: reasons.append('no_strict_tokens')
    if any(b!='certain' for b in row['boundaries']): reasons.append('uncertain_boundary')
    tokens=row['strict_tokens']; plain=not reasons
    return dict(plain=plain,single_token=plain and len(tokens)==1 and not row['boundaries'],reasons=reasons,clock_like_comments=list(row['inline_annotations']),clock_positions_not_verified=True)
