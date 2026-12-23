import runpy,sys
sys.argv=['tools/record_LR157_reading.py','results/LR157/v1/reading/01','data/metadata/LR157_reading_01_input.json']
runpy.run_path(sys.argv[0],run_name='__main__')
