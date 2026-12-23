"""Authored summaries and exact returned-byte predicate, no data selector."""
import json


def exact_return(result, raw):
    assert type(result) is dict and type(result.get('exit_code')) is int
    assert result['exit_code'] == 0
    assert 'session_id' not in result or result['session_id'] is None
    assert type(result.get('output')) is str
    assert result['output'].encode('ascii') == raw
    return True


def public(value):
    assert set(value) == {'views', 'primary', 'P1', 'P2'}
    return dict(experiment='E1102', scope='FIXED_STATE_FIRST_ATTEMPT_ELIGIBILITY_ONLY',
                primary=value['primary'], P1=value['P1'], P2=value['P2'],
                summaries=[view['summary'] for view in value['views']],
                no_new_generator_or_Java_execution=True,
                no_native_or_holdout_analysis=True,
                no_emitted_word_counterfactual_or_decipherment=True)


def render(value, qualifications, runtime_count):
    lines = ['# E1102 — Same-state first-prefix eligibility', '',
        '## Plain-language explanation', '',
        '**Question.** In the same saved program state, does a rule favoring one',
        'prefix admit fewer first attempts than the ordinary prefix rule?', '',
        '**Approach.** Keep every registered trigger event from the two unchanged',
        'E068 baseline traces. Give both rules the same saved random draw and first',
        'token. Compare only the first eligibility gate; do not generate new text.', '',
        '**Finding.** The registered conjunction is **' + str(value['primary']) + '**.',
        'The full per-run counts and paired outcomes follow below. Original gate',
        'consistency is ' + str(value['P1']) + '; any eligibility disagreement is ' + str(value['P2']) + '.', '',
        '**Limitations.** This is a restricted calculation about this program and',
        'two previously studied, manuscript-informed simulation runs. It is not a',
        'population estimate, full Java execution-equivalence proof or independent',
        'historical replication. A rejected first attempt can be followed by other',
        'attempts, and later random choices and generated words were not replayed.',
        'The result cannot attribute the earlier whole-text score mismatch to this',
        'rule, establish what a historical writer did, or identify a language.', '',
        '**Next step.** Close this fixed two-run eligibility fork. Use its result',
        'to describe the implementation accurately; do not tune a rule, add seeds',
        'or rescore the manuscript. Return to a separately justified evidence',
        'question. No key, sound, word meaning, translation or decipherment is',
        'established.', '',
        '## Complete registered outcomes', '',
        '| Seed | All selected attempts | Special eligible | Ordinary eligible | Ordinary minus special | Primary per seed |',
        '|---|---:|---:|---:|---:|---|']
    for view in value['views']:
        s = view['summary']
        lines.append('| ' + ' | '.join(str(s[key]) for key in
            ('seed', 'selected', 'special_eligible', 'ordinary_eligible', 'ordinary_minus_special', 'primary')) + ' |')
    lines += ['', 'Paired cells are ordered (special eligible, ordinary eligible).',
              'Every selected row and raw trace origin remains in both complete',
              'actor result files; individual source words are not displayed here.', '']
    for view in value['views']:
        s = view['summary']
        lines += ['Seed ' + str(s['seed']) + ': ' + json.dumps(s['paired_cells'], sort_keys=True) +
                  '; special fraction ' + str(s['special_eligible']) + '/' + str(s['selected']) +
                  '; ordinary fraction ' + str(s['ordinary_eligible']) + '/' + str(s['selected']) + '.', '']
    lines += ['## Provenance, verification and boundary', '',
        'Registration preceded implementation and trace-value interpretation.',
        'The exact E068 parent manifest and source/trace versions are bound in the',
        'preregistration. E029 was already resolved by E067; this new scope does not',
        'regrade it or E068. The discarded E1101 annotation candidate remains separate.', '',
        'A uses a text-line parser and threshold conditions. B uses manual byte',
        'framing and a table-indexed decision. They independently extract/check',
        'source tables and retain the duplicate source entry. The actual complete',
        'ledgers, offsets, line hashes, selections and summaries agree. The source',
        'first token is preserved rather than reconstructed from surface spelling.',
        'The q gate uses its explicit o/y exception, not the empty generic table.', '',
        'Core qualification covered10200 finite owned gate cases and25 malformed/',
        'cap refusals. Complete fresh-worker qualification and exact binary return',
        'checks were also completed before the frozen local release. Selected',
        str(runtime_count) + ' runtime files include all inherited52 plus directly',
        'declared selected module files and the pinned Git executable as needed.',
        'This is not all transitive imports, Git dependencies/configuration, OS,',
        'backend or independent semantic verification. Both workers share a',
        'qualified printable-ASCII/TAB/LF framing boundary; no other control',
        'bytes are normalized or admitted.', '',
        'The shared formal interpretation, standard libraries/runtime and existing',
        'source limit independence. Software agreement is not another historical',
        'witness, paleographer or actual Java program execution. Only the defined',
        'first-candidate gate is compared; no later random draw or final word is',
        'a paired counterfactual. No p-value, calibrated uncertainty or historical',
        'mechanism probability is inferred from these two deterministic runs.', '',
        'Original results, failures, raw/checksums, separate witnesses, uncertainty,',
        'frozen protocols, split/exposure logs, closed holdouts,31originalpartials,',
        'six technical nonpasses, exact missing-normal paths, LFS and local commit',
        'mapping remain preserved. Original trace bytes were mechanically parsed;',
        'opaque hashing is also file I/O and was not called zero access. Source',
        'strings are legacy simulator DEVELOPMENT material, not newly unused native',
        'text. No network, source page/image, protected/native corpus, new generator,',
        'Java run, package/environment, GPU/Azure, contact, publication, push or reset.', '']
    return '\n'.join(lines)
