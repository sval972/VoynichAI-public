def qualify():
 from tools.E983_view_A import view as A
 from tools.E983_view_B import view as B
 values=['','x'*4095,'x'*4096,'x'*4097,'é🙂'*2050,'Gibberish - DC_02Gibberish - DC_02',' # Gibberish - DA_03\n','Gibberish - DC_020','gibberish - DC_02','Gibberish - DC_0'+'\\x32','Gibberish - DC_07\r\nGibberish - DC_19']
 cases=[]
 for i,text in enumerate(values):
  a=A(text);b=B(text);assert a==b and a['UTF8_tail']==text[-4096:]and a['start_scalar']==max(0,len(text)-4096);cases.append(i)
 assert A(values[5])['missing_ID_literal_occurrences'][0]['count']==2
 # Literal occurrence is substring identity, not a token or filename-boundary test.
 assert A(values[7])['missing_ID_literal_occurrences'][0]['count']==1
 assert all(v['count']==0 for v in A(values[8])['missing_ID_literal_occurrences'])
 return dict(status='PASS',owned_cases=cases,scalar_offsets_not_UTF8_byte_offsets=True,near_longer_literal_is_counted_as_substring_not_identity_mapping=True)
