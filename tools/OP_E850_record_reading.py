import runpy,sys
sys.argv=['tools/record_E850_reading_v4.py','results/E850/v1/reading','data/metadata/E850_reading_input.json']
runpy.run_path(sys.argv[0],run_name='__main__')
