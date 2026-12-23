"""Independent alignment cut vectors and literal key checks; no native search."""
import itertools,math,gzip,json
from src.statistics.codeword_decodability import remainder_decision
from tools.E569_product_automaton_oracle import decide as product_decide

def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(x) for x in f]

def cuts(word,raw,L):
    extra=len(raw)-len(word);result=set()
    if not 0<=extra<=(L-1)*len(word):return result
    for doubled in itertools.combinations(range(len(word)),extra):
        twos=set(doubled);key={};owner={};pos=0;valid=True
        for i,u in enumerate(word):
            n=1+(i in twos);v=raw[pos:pos+n];pos+=n
            if (u in key and key[u]!=v) or (v in owner and owner[v]!=u):valid=False;break
            key[u]=v;owner[v]=u
        if valid:result.add(tuple(sorted(key.items())))
    return result

def canonical_audit(path):
    result={}
    for c in read(path):
        ident=(tuple(c['word_pattern']),tuple(c['raw_pattern']),c['L']);r=c['result'];raw=''.join(chr(0xe000+i) for i in ident[1]);expected=cuts(ident[0],raw,ident[2]);actual={tuple((u,v) for u,v in row) for row in r['bindings']};assert actual<=expected
        if r['enumeration_complete']:assert actual==expected
        assert ident not in result;result[ident]=(actual,r['enumeration_complete'])
    return result

def local(values):
    inverse=list(dict.fromkeys(values));positions={v:i for i,v in enumerate(inverse)};return tuple(positions[v] for v in values),inverse

def table_audit(t,s,canonical):
    D=sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1));assert t['original_domain']==D
    if D<len(s['unit_inventory']):assert t['original_capacity_impossible'] and t['tables'] is None;return 0
    assert not t['original_capacity_impossible'] and len(t['tables'])==len(s['observed_option_groups']);pairs=0
    if t['status']=='COMPLETE':assert all(g['status']=='COMPLETE' for g in t['tables'])
    for group,table in zip(s['observed_option_groups'],t['tables']):
        actual={tuple((u,v) for u,v in row['bindings']):row['supports'] for row in table['rows']};assert len(actual)==len(table['rows']);expected={};allcomplete=True
        for ri,raw in enumerate(group):
            for wi,w in enumerate(s['plaintext_words']):
                if not len(w)<=len(raw)<=s['max_codeword_length']*len(w):continue
                wp,units=local(w);rp,atoms=local(raw);identity=(wp,rp,s['max_codeword_length']);pairs+=1
                if identity not in canonical:allcomplete=False;continue
                options,complete=canonical[identity];allcomplete &= complete
                for row in options:
                    literalrow=tuple(sorted((units[u],''.join(atoms[ord(a)-0xe000] for a in v)) for u,v in row));expected.setdefault(literalrow,[]).append([ri,wi])
        for row,supports in actual.items():assert row in expected and all(x in expected[row] for x in supports)
        if table['status']=='COMPLETE':assert allcomplete and actual==expected
    return pairs

def fits(key,s):
    encoded={''.join(key[u] for u in w) for w in s['plaintext_words'] if set(w)<=set(key)}
    return all(any(raw in encoded for raw in g) for g in s['observed_option_groups'])

def certificate(key,s):
    assert len(key)==len(set(key.values())) and set(key)<=set(s['unit_inventory'])
    assert all(type(u) is int and type(v) is str and 1<=len(v)<=s['max_codeword_length'] and set(v)<=set(s['atom_alphabet']) for u,v in key.items()) and fits(key,s)
    D=sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1));unused=[u for u in s['unit_inventory'] if u not in key]
    return dict(bindings=[[u,key[u]] for u in sorted(key)],unassigned_units=unused,full_completion_count=math.perm(D-len(key),len(unused)),one_partial_existence_witness_not_reading_domains=True)

def ud(codes):
    a=remainder_decision(codes);b=product_decide(codes);assert a['status']==b['status']=='COMPLETE' and a['uniquely_decodable']==b['uniquely_decodable'];return a['uniquely_decodable']

def formal_extension(key,s):
    if not ud(list(key.values())):return None
    used={a for g in s['observed_option_groups'] for raw in g for a in raw};fresh=[a for a in s['atom_alphabet'] if a not in used];unused=[u for u in s['unit_inventory'] if u not in key]
    if len(fresh)<len(unused):return None
    full=dict(key);full.update(zip(unused,fresh));assert certificate(full,s)['full_completion_count']==1 and ud(list(full.values()))
    return dict(full_bindings=[[u,full[u]] for u in s['unit_inventory']],UD_completion_lower_bound=math.perm(len(fresh),len(unused)),unrestricted_count_not_UD_count=True)
