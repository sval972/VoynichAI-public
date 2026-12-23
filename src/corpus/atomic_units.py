"""E008 scoped, reversible plain-token conversion to atomic STA identifiers.

Implements global rule priority for the documented context-free lowercase subset.
It is deliberately not a general IVTFF or bitrans parser.
"""
from dataclasses import dataclass
from pathlib import Path
import re

@dataclass(frozen=True)
class Rule:
    code:str
    spelling:str
    source_line:int

class UnitMap:
    def __init__(self,text):
        lines=text.splitlines()
        header=lines[0].split()
        if len(header)!=3 or header[:2]!=['##BIT','STA1'] or header[2] not in ['Eva-','EvaT']:
            raise ValueError('Unsupported rule header')
        if lines[1:4]!=['#=~','<(comment)>','#(comment) ']:
            # Ignore trailing spaces only; reject any extra general-parser directives.
            if [s.rstrip() for s in lines[1:4]]!=['#=~','<(comment)>','#(comment)']:
                raise ValueError('Unsupported directive set')
        self.alphabet=header[2];self.all_rules=[];self.rules=[]
        for number,line in enumerate(lines[4:],5):
            if not line.strip():continue
            parts=line.split()
            if len(parts)!=2 or not re.fullmatch(r'[A-Z][1-9a-z]',parts[0]):raise ValueError('Unsupported rule record')
            rule=Rule(parts[0],parts[1],number);self.all_rules.append(rule)
            if re.fullmatch(r'[a-z]+',rule.spelling):self.rules.append(rule)
        if not self.rules:raise ValueError('Empty scoped mapping')
        if len({r.code for r in self.rules})!=len(self.rules) or len({r.spelling for r in self.rules})!=len(self.rules):
            raise ValueError('Non-injective rule table')
        self.priority=sorted(self.rules,key=lambda r:-len(r.spelling))
        self.inverse={r.code:r.spelling for r in self.rules}
    @classmethod
    def read(cls,path):return cls(Path(path).read_text('utf-8-sig'))
    def encode(self,token):
        if not isinstance(token,str) or not re.fullmatch('[a-z]+',token):raise ValueError('Plain nonempty lowercase token required')
        # A segment retains offsets in the original policy token; None means unconverted.
        pieces=[(0,len(token),None)]
        for rule in self.priority:
            following=[]
            for start,end,old in pieces:
                if old is not None:following.append((start,end,old));continue
                cursor=start
                while True:
                    hit=token.find(rule.spelling,cursor,end)
                    if hit<0:break
                    if cursor<hit:following.append((cursor,hit,None))
                    following.append((hit,hit+len(rule.spelling),rule));cursor=hit+len(rule.spelling)
                if cursor<end:following.append((cursor,end,None))
            pieces=following
        if any(rule is None for _,_,rule in pieces):raise ValueError('Unmapped lowercase input')
        spans=[{'start':a,'end':b,'code':r.code,'rule_line':r.source_line} for a,b,r in pieces]
        units=[r['code'] for r in spans]
        if self.decode(units)!=token:raise AssertionError('Round-trip failure')
        return units,spans
    def decode(self,units):
        if not isinstance(units,(list,tuple)) or not units:raise ValueError('Nonempty atomic sequence required')
        if any(not isinstance(u,str) or u not in self.inverse for u in units):raise ValueError('Unknown atomic unit')
        return ''.join(self.inverse[u] for u in units)
    def unpack(self,serialized):
        if not isinstance(serialized,str) or not serialized or len(serialized)%2:raise ValueError('Even nonempty STA byte string required')
        units=[serialized[i:i+2] for i in range(0,len(serialized),2)];self.decode(units);return units
    def canonical(self,units):return self.encode(self.decode(units))[0]==list(units)
