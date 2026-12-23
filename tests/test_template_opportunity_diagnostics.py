from importlib.util import spec_from_file_location,module_from_spec


def test_wrong_unfamiliar_prediction_is_retained_as_an_opportunity():
    spec=spec_from_file_location('invented_study_fixture','tests/test_internal_template_study.py')
    module=module_from_spec(spec);spec.loader.exec_module(module)
    from tools.template_opportunity_diagnostics import census
    results=[]
    for audit in (False,True):
        records,fit=module.fixture(audit)
        for record in records:record.update(fold=0,group=record['page'])
        result=census(records,{0:fit},audit)
        assert result['totals']['words']==6
        assert result['totals']['unfamiliar_words']==2
        assert result['totals']['unfamiliar_target_family_hits']==1
        assert result['totals']['unfamiliar_variable_opportunities']==2
        assert result['groups_with_unfamiliar_variable_opportunities']==2
        assert result['additional_gate'] is False
        results.append(result)
    assert results[0]==results[1]
