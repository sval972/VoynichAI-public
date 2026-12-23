import runpy,sys
sys.argv=['tools/record_LR155_reading.py','results/LR155/v1/reading/01','data/metadata/LR155_reading_01_input.json']
runpy.run_path(sys.argv[0],run_name='__main__')
