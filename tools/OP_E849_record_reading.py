import runpy,sys
sys.argv=['tools/record_E849_reading.py','results/E849/v1/reading','data/metadata/E849_reading_input.json']
runpy.run_path(sys.argv[0],run_name='__main__')
