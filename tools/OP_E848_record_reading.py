import runpy,sys
sys.argv=['tools/record_E848_reading.py','results/E848/v1/reading','data/metadata/E848_reading_input.json']
runpy.run_path(sys.argv[0],run_name='__main__')
