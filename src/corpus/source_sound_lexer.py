"""Restricted source-table parser and explicit literal basic-sound conversion.

This is a project policy, not the complete upstream transliterator. No Unicode
normalization, case folding, unknown passthrough or raw-source modification.
"""
import json,re

SOUND_KEYS=tuple(('A AA I II U UU R RR L LL EE AI OO AU KA KHA GA GHA NGA CA CHA JA JHA NYA TTA TTHA DDA DDHA NNA TA THA DA DHA NA PA PHA BA BHA MA YA RA LA VA SHA SSA SA HA LLA ANUSVARA VISARGA').split())
MARKER_KEYS=('CANDRABINDU','AVAGRAHA')
STRING=r'"(?:[^"\\]|\\.)*"'
DECL=re.compile(r'const ([A-Z0-9_]+): &str = ('+STRING+r');')
ROW=re.compile(r'\(([A-Z0-9_]+|'+STRING+r'),\s*('+STRING+r')\),')

def string_value(raw):
    try:v=json.loads(raw)
    except (ValueError,TypeError) as e:raise ValueError('Unsupported string syntax') from e
    if not isinstance(v,str):raise ValueError('String literal required')
    return v

def parse_tables(text):
    constants={};tables={};lines=text.splitlines()
    for i,line in enumerate(lines,1):
        m=DECL.fullmatch(line.strip())
        if m:
            key=m[1]
            if key in constants:raise ValueError('Duplicate declaration: '+key)
            constants[key]=dict(value=string_value(m[2]),line=i)
    for name in ('IAST','SLP1'):
        header=f'pub const {name}: &[(&str, &str)] = &['
        starts=[i for i,s in enumerate(lines) if s.strip()==header]
        if len(starts)!=1:raise ValueError('One exact named table required: '+name)
        rows=[];closed=False
        for i in range(starts[0]+1,len(lines)):
            line=lines[i].strip()
            if line=='];':closed=True;break
            if not line:continue
            m=ROW.fullmatch(line)
            if not m:raise ValueError('Unsupported table row at '+str(i+1))
            token=m[1]
            if token.startswith('"'):key=None;canonical=string_value(token)
            else:
                key=token
                if key not in constants:raise ValueError('Unknown declaration: '+key)
                canonical=constants[key]['value']
            rows.append(dict(key=key,canonical=canonical,literal=string_value(m[2]),line=i+1,table=name))
        if not closed:raise ValueError('Unclosed table: '+name)
        tables[name]=rows
    return dict(constants=constants,tables=tables)

class SoundLexer:
    def __init__(self,parsed):
        self.parsed=parsed;self.mapping={};self.excluded=[];slp={};selected=set(SOUND_KEYS+MARKER_KEYS)
        for row in parsed['tables']['SLP1']:
            if row['key'] in selected:slp.setdefault(row['key'],[]).append(row)
            else:self.excluded.append(dict(**row,reason='OUTSIDE_EXPLICIT_SOUND_OR_MARKER_KEYS'))
        for key in selected:
            values={r['literal'] for r in slp.get(key,[])}
            if len(values)!=1 or any(len(v)!=1 or not v.isascii() for v in values):raise ValueError('Missing/conflicting/non-ASCII sound unit: '+key)
        covered=set();self.alias_rows=[]
        for row in parsed['tables']['IAST']:
            key=row['key']
            if key not in selected:
                self.excluded.append(dict(**row,reason='OUTSIDE_EXPLICIT_SOUND_OR_MARKER_KEYS'));continue
            literal=row['literal'];covered.add(key)
            if not literal:raise ValueError('Empty source token')
            output=slp[key][0]['literal'];record=dict(**row,slp1=output,kind='SOUND' if key in SOUND_KEYS else 'MARKER',SLP1_source_rows=slp[key])
            self.alias_rows.append(record)
            if literal in self.mapping and self.mapping[literal]['slp1']!=output:raise ValueError('Conflicting literal alias')
            if literal not in self.mapping:self.mapping[literal]=dict(slp1=output,records=[])
            self.mapping[literal]['records'].append(record)
        if covered!=selected:raise ValueError('Selected key lacks IAST counterpart')
        self.tokens=sorted(self.mapping,key=lambda s:(-len(s),s))

    def convert_word(self,text):
        if not isinstance(text,str):raise ValueError('Literal string required')
        pos=0;tokens=[];units=[]
        while pos<len(text):
            matches=[s for s in self.tokens if text.startswith(s,pos)]
            if not matches:return dict(status='NOT_CONVERTIBLE',original=text,units=None,unknown_offset=pos,tokens=tokens,normalization='NONE')
            token=matches[0];record=self.mapping[token];end=pos+len(token)
            tokens.append(dict(start=pos,end=end,literal=text[pos:end],slp1=record['slp1'],source_rows=[r['line'] for r in record['records']],kinds=sorted({r['kind'] for r in record['records']})))
            units.append(record['slp1']);pos=end
        assert ''.join(t['literal'] for t in tokens)==text
        return dict(status='EXACT_LITERAL_CONVERSION',original=text,units=units,unknown_offset=None,tokens=tokens,normalization='NONE')

    def convert_components(self,components):
        parts=[self.convert_word(s) for s in components]
        good=all(p['status']=='EXACT_LITERAL_CONVERSION' for p in parts)
        return dict(status='EXACT_LITERAL_CONVERSION' if good else 'NOT_CONVERTIBLE',parts=parts,units=[u for p in parts for u in p['units']] if good else None,component_unit_lengths=[len(p['units']) if p['units'] is not None else None for p in parts],component_boundaries_preserved=True)
