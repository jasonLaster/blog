import os,sys,json
from pathlib import Path
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'engine'))
from live_render import prepare,frame
sc=prepare(6)
sc.cycles.device='CPU'
for pick in sys.argv[sys.argv.index('--')+1:]:
    cam=json.loads((base/'tools'/f'{pick}.json').read_text())
    frame(sc,cam,'navy','overcast',520,base/'checks'/f'{pick}-preview.jpg')
