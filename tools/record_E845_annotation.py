import sys,runpy
sys.argv=['tools/record_E845.py','annotations','data/metadata/E845_annotation_input.json']
runpy.run_path('tools/record_E845.py',run_name='__main__')
