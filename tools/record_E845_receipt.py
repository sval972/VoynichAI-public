import sys,runpy
sys.argv=['tools/record_E845.py','receipt','data/metadata/E845_receipt_input.json']
runpy.run_path('tools/record_E845.py',run_name='__main__')
