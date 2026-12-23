# Re-runs sample89_original_sampling_script.py (seed 20261017) with its path placeholders set to real folders. Inputs are read only.
# Usage: python3 -I sample89_reproduce.py INPUT_FOLDER OUTPUT_FOLDER
import re,sys,hashlib,json,csv
IN,out=sys.argv[1].rstrip('/')+'/',sys.argv[2]
src=open('sample89_original_sampling_script.py',encoding='utf-8').read()
src=src.replace('"OUTPUT_DIR"',repr(out)).replace('INPUT_DIR/',IN)
exec(compile(src,'sample89_original_sampling_script.py','exec'))
