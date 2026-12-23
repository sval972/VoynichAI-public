"""Verify enumeration and grouping compatibility on finite owned universes."""

from itertools import product

from src.statistics import consistent_edit_bridge as model, edit_bridge_contact as contact
from tools import E1570_rules as rules
from tools.edit_seed_component_checks import distance


def snapshot(alphabet='abc',extra=()):
    letters = tuple(alphabet)+tuple(extra)
    codes = tuple(f'A{c}' for c in '123456789abcdefghijklmnopqrstuvwxyz')
    scoped = [dict(code=code,spelling=letter,source_line=5+i)
              for i,(code,letter) in enumerate(zip(codes,letters))]
    return {s:dict(input_alphabet=rules.projection.SOURCE_INFO[s][0],target='STA1 detailed',scoped_rules=scoped)
            for s in ('ZL','IT')}


def methods(src,audit):
    models = rules.compile_snapshot(src)
    sources = ('ZL','IT')
    decoders = [models[s].decode for s in sources]
    alphabets = [tuple(sorted(models[s].inverse)) for s in sources]
    def encode(word,i):
        try:
            return tuple(rules.encode_word(word,sources[i],src,models,audit)[0])
        except rules.UnmappedGroupingWord:
            return None
    return decoders,alphabets,encode


def qualify():
    src = snapshot(extra=('bb','cc'))
    words = {'aac':{0},'bbabc':{1},'abccc':{2}}
    decoders,alphabet,encode = methods(src,False)
    forms = [{tuple(w):c for w,c in words.items()}]+[{encode(w,i):c for w,c in words.items()} for i in range(2)]
    assert all(distance(x,y)>1 for channel in forms for x,y in product(channel,repeat=2) if x!=y)
    indexes = [contact.ContactIndex(channel) for channel in forms]
    trial = model.solve(indexes,{0,1},{2},decoders,alphabet,encode)
    assert trial['remaining']==0
    known = model.channel_contacts(tuple('abc'),indexes,encode)
    assert known[0]=={0} and known[1]==known[2]=={0,1,2}
    assert model.channel_contacts(('a',contact.UNSEEN,'c'),indexes,encode)==[{0},set(),set()]
    agree = []
    checked = 0
    # Each new canonical unit contributes at most two letters in this owned fixture.
    for length in range(1,max(map(len,words))+3):
        for seq in product('abc',repeat=length):
            if ''.join(seq) in words:
                continue
            current = [seq,encode(''.join(seq),0),encode(''.join(seq),1)]
            exact = [set().union(*(c for original,c in table.items() if distance(x,original)<=1))
                     for x,table in zip(current,forms,strict=True)]
            tested = model.channel_contacts(seq,indexes,encode)
            assert exact==tested
            if {0,1} & set().union(*exact):
                agree.append(seq)
            checked += 1
    generated = set(model.candidates(indexes,{0,1},decoders,alphabet))
    assert set(agree)<=generated
    ia = [contact.ContactIndex(channel,True) for channel in forms]
    ad,aa,ae = methods(src,True)
    assert model.solve(ia,{0,1},{2},ad,aa,ae)==trial
    return dict(status='PASS',source_payload_reads=0,exhaustive_literal_words=checked,
                legal_cross_channel_bridge=True,all_relevant_candidates_enumerated=True,
                literal_only_out_of_domain_symbol=True,independent_encoder_and_contacts=True)
