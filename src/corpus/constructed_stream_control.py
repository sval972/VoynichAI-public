"""Explicit oracle-assisted constructed control, never a native transcription."""
def literal(c):return dict(kind='LITERAL',text=c)

def construct_control(words,alphabet,symbol_by_action,mechanism,withheld_letters):
    modes=['LITERAL_ONLY','LITERAL_NULL','LITERAL_NULL_COPY']
    if mechanism not in modes:raise ValueError('Unknown mechanical encoder')
    if not words or any(not isinstance(w,str) or not w for w in words):raise ValueError('Nonempty literal word candidates required')
    if len(set(alphabet))!=len(alphabet) or any(not isinstance(c,str) or len(c)!=1 for c in alphabet):raise ValueError('Explicit unique character alphabet required')
    if not set(withheld_letters)<=set(alphabet):raise ValueError('Withheld set outside design alphabet')
    tokens=['LIT:'+c for c in alphabet]+['NULL','COPY']
    if set(symbol_by_action)!=set(tokens) or len(set(symbol_by_action.values()))!=len(tokens):raise ValueError('Complete injective opaque codebook required')
    text=''.join(words)
    if not set(text)<=set(alphabet):raise ValueError('Unseen source character; no automatic expansion')
    units=[];steps=[];teacher={};nulls=copies=0
    for i,c in enumerate(text):
        copying=mechanism=='LITERAL_NULL_COPY' and i>0 and c==text[i-1];token='COPY' if copying else 'LIT:'+c;action=dict(kind='COPY') if copying else literal(c);symbol=symbol_by_action[token];units.append(symbol);teacher[symbol]=action;steps.append(dict(encoded_position=len(units)-1,source_character_index=i,action_token=token,teacher_action=action));copies+=int(copying)
        if mechanism!='LITERAL_ONLY' and (i+1)%4==0:
            symbol=symbol_by_action['NULL'];units.append(symbol);teacher[symbol]=dict(kind='NULL');steps.append(dict(encoded_position=len(units)-1,source_character_index=None,after_source_character_index=i,action_token='NULL',teacher_action=dict(kind='NULL')));nulls+=1
    pool=[literal(c) for c in sorted(set(withheld_letters))]
    if mechanism!='LITERAL_ONLY':pool.append(dict(kind='NULL'))
    if mechanism=='LITERAL_NULL_COPY':pool.append(dict(kind='COPY'))
    domains={};known=[];unknown=[]
    for symbol in sorted(teacher):
        action=teacher[symbol]
        if action['kind']=='LITERAL' and action['text'] not in withheld_letters:domains[symbol]=[dict(action)];known.append(symbol)
        else:domains[symbol]=[dict(v) for v in pool];unknown.append(symbol)
        assert teacher[symbol] in domains[symbol]
    cuts=[];n=0
    for w in words:n+=len(w);cuts.append(n)
    request=dict(units=units,domains=domains,eligible=sorted(alphabet),literal_values_distinct=True,gap_positions=list(range(3,len(units),3)))
    truth=dict(role='TRUTH_ONLY_CONSTRUCTED_CONTROL_EVALUATION',original_words=list(words),projected_stream=text,original_word_boundaries=cuts,teacher_observed_key={u:teacher[u] for u in sorted(teacher)},teacher_assignment_indices=[domains[u].index(teacher[u]) for u in sorted(domains)],encoding_steps=steps,mechanism=mechanism,withheld_letters=sorted(set(withheld_letters)),known_observed_literal_symbols=known,unknown_observed_symbols=unknown,observed_symbols=len(domains),full_design_alphabet=len(alphabet),source_characters=len(text),encoded_units=len(units),inserted_nulls=nulls,copy_occurrences=copies,oracle_known_key_entries=True,not_authentic_historical_ciphertext=True)
    return request,truth
