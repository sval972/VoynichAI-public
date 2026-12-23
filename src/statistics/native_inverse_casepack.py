"""Literal packaging only: no language normalization or physical-glyph claim."""
def literal_lexicon(words):
    if (not isinstance(words,list) or not words or len(set(words))!=len(words)
            or any(type(w) is not str or not w or len(w)>128 or any(0xd800<=ord(c)<=0xdfff for c in w) for w in words)):
        raise ValueError('Distinct nonempty literal vocabulary required')
    symbols=sorted(set(''.join(words)))
    if len(symbols)>64:raise ValueError('Qualified inventory bound exceeded')
    indices={c:i for i,c in enumerate(symbols)}
    return dict(words=words,unit_symbols=symbols,unit_inventory=list(range(len(symbols))),plaintext_words=[[indices[c] for c in w] for w in words])

def formal_alphabet(labels):
    if (not isinstance(labels,list) or not labels or len(set(labels))!=len(labels) or len(labels)>4096
            or any(type(s) is not str or not s for s in labels)):
        raise ValueError('Distinct complete supplied formal alphabet required')
    labels=sorted(labels);atoms=[chr(0xe000+i) for i in range(len(labels))]
    return dict(formal_labels=labels,atom_alphabet=atoms,label_to_atom=dict(zip(labels,atoms)))

def render_routes(routes,alphabet):
    mapping=alphabet['label_to_atom']
    if not isinstance(routes,list) or any(not isinstance(r,list) or not r or len(r)>128 or any(c not in mapping for c in r) for r in routes):
        raise ValueError('Every route atom must belong to the supplied full source alphabet')
    return [''.join(mapping[c] for c in r) for r in routes]

def known_control(lexicon,selected_words,alphabet,mixed=False):
    if not selected_words or any(w not in lexicon['words'] for w in selected_words):raise ValueError('Known words must be in exact fitting vocabulary')
    symbols=lexicon['unit_symbols'];atoms=alphabet['atom_alphabet'];needed=len(symbols)+int(mixed)
    if len(atoms)<needed:raise ValueError('Known control needs enough distinct source atoms')
    key={i:atoms[i] for i in range(len(symbols))};special=min(set(''.join(selected_words))) if mixed else None
    if mixed:key[symbols.index(special)]=atoms[len(symbols)]+key[symbols.index(special)]
    unit_index={c:i for i,c in enumerate(symbols)};observed=[''.join(key[unit_index[c]] for c in w) for w in selected_words]
    assert len(set(key.values()))==len(key)
    return dict(observed_occurrences=observed,max_codeword_length=2 if mixed else 1),dict(actual_key=[[u,key[u]] for u in sorted(key)],selected_words=selected_words,mixed_symbol=special)
