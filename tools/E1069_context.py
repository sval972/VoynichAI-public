"""Validate the externally captured tool invocation chain, never infer it from worker claims."""
def validate_capture(capture,planned):
    assert type(capture)is dict and set(capture)=={'invocations'}
    rows=capture['invocations'];assert type(rows)is list and 1<=len(rows)<=5
    assert rows[0]['tool']=='exec_command'and rows[0]['args']==planned
    session=None
    for i,row in enumerate(rows):
        assert type(row)is dict and set(row)=={'tool','args','result'}
        result=row['result'];assert type(result)is dict and type(result.get('output'))is str
        if i:
            assert row['tool']=='write_stdin'and row['args']==dict(session_id=session,chars='',yield_time_ms=1000,max_output_tokens=1000)
        assert type(result.get('exit_code'))is int or result.get('exit_code')is None
        if result.get('session_id')is not None:
            assert type(result['session_id'])is int and result.get('exit_code')is None
            if session is None:session=result['session_id']
            assert result['session_id']==session and i<len(rows)-1
        else:assert result.get('exit_code')==0 and i==len(rows)-1
    return True
