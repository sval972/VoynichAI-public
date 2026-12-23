"""Independent direct equations and full-key checks; no reading producer import."""
def verify_readings(spec,key_rows,hints,result):
    key=dict(key_rows);units=spec['unit_inventory'];alphabet=set(spec['atom_alphabet']);L=spec['max_codeword_length'];words=spec['plaintext_words'];groups=spec['observed_option_groups'];h=dict(hints)
    assert len(key)==len(key_rows) and set(key)==set(units) and len(set(key.values()))==len(key) and all(1<=len(v)<=L and set(v)<=alphabet for v in key.values())
    expected=[]
    for gi,options in enumerate(groups):
        local=[]
        for ri,raw in enumerate(options):
            for wi,word in enumerate(words):
                if gi in h and h[gi]!=wi:continue
                if ''.join(key[u] for u in word)==raw:local.append([ri,wi])
        expected.append(local)
    assert result['readings_by_group']==expected
    assert result['candidate_pairs_by_group']==[len(pairs) for pairs in expected]
    assert result['candidate_word_ids_by_group']==[len({p[1] for p in pairs}) for pairs in expected]
    assert result['candidate_raw_indices_by_group']==[len({p[0] for p in pairs}) for pairs in expected]
    assert result['groups_without_candidate']==[i for i,pairs in enumerate(expected) if not pairs]
    assert result['status']==('FIXED_KEY_COMPATIBLE' if all(expected) else 'FIXED_KEY_INCOMPATIBLE') and result['complete_supplied_key_only'] and result['no_parent_exclusion_uniqueness_or_search']
    return expected
