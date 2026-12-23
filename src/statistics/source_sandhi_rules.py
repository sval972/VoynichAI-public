"""Source-derived Python port of one pinned generator, not Rust-runtime parity.

Literal behavior, apparent omissions and duplicate triples are retained.
No full splitter, morphology, dictionary, semantic or language claim.
"""
import hashlib,re

PORT_COMMIT='8da2f90bee3ce1c07505fa432fc3729e3f7e02ea'
AC='aAiIuUfFxXeEoO'
HAL='kKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzsh'
VOICED='aAiIuUfFxXeEoOgGNjJYqQRdDnbBmyrlvh'
NASAL='NYRnm'
RANGES={'a_sandhi':(107,125),'ik_sandhi':(128,141),'ec_sandhi':(144,160),'as_sandhi':(173,192),'aas_sandhi':(195,210),'other_s_sandhi':(213,238),'t_sandhi':(241,268),'n_sandhi':(271,303),'m_sandhi':(306,314),'other_cons_sandhi':(316,351),'ac_sandhi':(354,362),'visarga_sandhi':(365,372)}
DIRGHA={c:v for chars,v in [('aA','A'),('iI','I'),('uU','U'),('fF','F'),('xX','X'),('e','e'),('E','E'),('o','o'),('O','O')] for c in chars}
YAN={c:v for chars,v in [('iI','y'),('uU','v'),('fF','r'),('xX','l')] for c in chars}

def ru_khar(vowel,second):return vowel+({'c':'S','C':'S','w':'z','W':'z','t':'s','T':'s'}.get(second,'H'))

def generate_rules(source_text):
    lines=source_text.splitlines()
    if 'const AC: &str = "'+AC+'";' not in source_text or 'const HAL: &str = "'+HAL+'";' not in source_text:raise ValueError('Different source alphabet')
    for fn,(a,b) in RANGES.items():
        if not lines[a-1].startswith('fn '+fn+'(') or lines[b-1]!='}':raise ValueError('Different source function layout: '+fn)
    digest=hashlib.sha256(source_text.encode('utf8')).hexdigest();rows=[]
    def add(fn,first,second,result,branch):
        rows.append(dict(id=f'V{len(rows)+1:06d}',ordinal=len(rows),function=fn,source_lines=list(RANGES[fn]),branch=branch,first=first,second=second,result_literal=result,result_ascii_spaceless=result.replace(' ',''),spacing_policy='LITERAL_PLUS_SEPARATE_ASCII_U0020_REMOVAL',source_commit=PORT_COMMIT,source_sha256=digest))
    # ac_sandhi dispatch: a, ik, ec, then vowel before C.
    a_results={c:v for chars,v in [('aA','A'),('iI','e'),('uU','o'),('fF','ar'),('xX','al'),('eE','E'),('oO','O')] for c in chars}
    for first in 'aA':
        for second in AC:add('a_sandhi',first,second,a_results[second],'VOWEL_MATCH')
    for first in 'iIuUfF': # Deliberately follows source loop, NOT x/X in comment.
        for second in AC:
            similar=first.lower()==second.lower()
            add('ik_sandhi',first,second,DIRGHA[second] if similar else YAN[first]+' '+second,'SAVARNA' if similar else 'YAN')
    for second in AC:add('ec_sandhi','e',second,"e '" if second=='a' else 'a '+second,'E_A' if second=='a' else 'E_OTHER')
    for second in AC:add('ec_sandhi','E',second,'A '+second,'AI')
    for second in AC:add('ec_sandhi','O',second,'Av '+second,'AU')
    for first in 'aiufx':add('ac_sandhi',first,'C',first+' cC','BEFORE_C')
    # visarga_sandhi dispatch: as, As, other r/s, empty-right fallback.
    for second in AC:add('as_sandhi','as',second,"o '" if second=='a' else 'a '+second,'VOWEL_A' if second=='a' else 'VOWEL_OTHER')
    for second in HAL:add('as_sandhi','as',second,('o' if second in VOICED else ru_khar('a',second))+' '+second,'VOICED' if second in VOICED else 'KHAR')
    for second in AC:add('aas_sandhi','As',second,'A '+second,'VOWEL')
    for second in HAL:add('aas_sandhi','As',second,('A' if second in VOICED else ru_khar('A',second))+' '+second,'VOICED' if second in VOICED else 'KHAR')
    for vowel in 'aAiIuUfFeEoO':
        for ending in 'rs':
            first=vowel+ending
            if first in ('as','As'):continue
            for second in AC:add('other_s_sandhi',first,second,vowel+'r '+second,'VOWEL')
            for second in HAL:
                if second in VOICED:result=DIRGHA[vowel] if second=='r' else vowel+'r';branch='VOICED_R' if second=='r' else 'VOICED_OTHER'
                else:result=ru_khar(vowel,second);branch='KHAR'
                add('other_s_sandhi',first,second,result+' '+second,branch)
    add('visarga_sandhi','s','','H','EMPTY_RIGHT')
    # hal_sandhi dispatch: t, n, m, other consonants.
    for second in AC:add('t_sandhi','t',second,'d '+second,'VOWEL')
    add('t_sandhi','t','S','c C','SPECIAL_S')
    add('t_sandhi','t','h','d D','SPECIAL_H')
    for second in 'NYRnm':add('t_sandhi','t',second,'n '+second,'NASAL')
    for second in 'gGcCjJwWqQdDbByrlv':
        first_result={'c':'c','C':'c','j':'j','J':'j','w':'w','W':'w','q':'q','Q':'q','l':'l'}.get(second,'d')
        add('t_sandhi','t',second,first_result+' '+second,'CONSONANT_MATCH')
    for vowel in 'ai':
        for second in AC:add('n_sandhi',vowel+'n',second,vowel+'nn '+second,'SHORT_VOWEL_N')
    n_result={'j':'Y','J':'Y','S':'Y','q':'R','Q':'R','l':'~l','c':'MS','C':'MS','w':'Mz','W':'Mz','t':'Ms','T':'Ms'}
    for second in HAL:
        if second in n_result:add('n_sandhi','n',second,n_result[second]+' '+second,'CONSONANT_MATCH')
    add('n_sandhi','n','l','Ml l','NONNASAL_ENCODING_FALLBACK')
    add('n_sandhi','n','S','c C','SPECIAL_S')
    add('n_sandhi','n','h','d D','SPECIAL_H')
    for second in 'NYRnm':add('n_sandhi','n',second,'n '+second,'NASAL')
    for second in HAL:add('m_sandhi','m',second,'M '+second,'CONSONANT')
    for first in 'kwp':
        for second in HAL:
            if second not in VOICED:continue
            first_result={'k':'N','w':'R','p':'m'}[first] if second in NASAL else {'k':'g','w':'q','p':'b'}[first]
            second_result={'k':'G','w':'Q','p':'B'}[first] if second=='h' else second
            add('other_cons_sandhi',first,second,first_result+' '+second_result,'NASAL' if second in NASAL else 'H' if second=='h' else 'OTHER_VOICED')
    return rows
