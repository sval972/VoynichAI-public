"""Mechanical selection from already exposed literal training words only."""
import itertools,unicodedata
from tools.E468_unit_views import groups

def build(source_words):
    selected=[];seen=set()
    for index,word in enumerate(source_words):
        units=groups(word,'BASE_MARK')
        if word not in seen and len(units)==2 and all(unicodedata.category(u[0]).startswith('L') for u in units):
            seen.add(word);selected.append(dict(source_occurrence_index=index,literal_word=word,units=units))
            if len(selected)==4:break
    if len(selected)!=4:raise ValueError('Four eligible literal word types unavailable; no replacement rule')
    labels=sorted({u for row in selected for u in row['units']});size=len(labels)
    if not 3<=size<=8:raise ValueError('Selected inventory outside registered 3..8; no sample replacement')
    ids={u:i for i,u in enumerate(labels)};unit_words=[[ids[u] for u in row['units']] for row in selected];length=size-1
    domain=[''.join(v) for n in range(1,length+1) for v in itertools.product('01',repeat=n)]
    prefix=['1'*i+'0' for i in range(size-1)]+['1'*(size-1)]
    unique_values=[v[::-1] for v in prefix]
    ambiguous_values=['0','01','1']+[v for v in domain if v not in ['0','01','1']][:size-3]
    cases=[];truth=[]
    for name,values in [('UNIQUE_SUFFIX',unique_values),('AMBIGUOUS_CODE',ambiguous_values)]:
        key=dict(enumerate(values));raw_to_true={''.join(key[u] for u in word):word for word in unit_words[:3]}
        observations=sorted({''.join(key[u] for u in word) for word in unit_words[:3]})
        observations+=observations[:1]  # Repeat an observed type; no new source word.
        for count,arm in [(3,'THREE_WORD_LEXICON'),(4,'ADD_UNUSED_FOURTH')]:
            case_id=len(cases)
            cases.append(dict(case_id=case_id,encoder=name,arm=arm,plaintext_words=unit_words[:count],observed_occurrences=observations,unit_inventory=list(range(size)),atom_alphabet=['0','1'],max_codeword_length=length))
            # Collision entries remain explicit; actual source alignments are not
            # passed to inference. Store all possible generating source words.
            truth.append(dict(case_id=case_id,actual_key=[[u,key[u]] for u in range(size)],actual_source_candidates_by_raw={raw:[w for w in unit_words[:3] if ''.join(key[u] for u in w)==raw] for raw in sorted(set(observations))},codewords=values))
    return dict(solver_inputs=cases,audit_truth=truth,selection=selected,unit_labels=labels,unit_words=unit_words,unicode_version=unicodedata.unidata_version,no_normalization_or_source_replacement=True,source_training_exposed=True)
