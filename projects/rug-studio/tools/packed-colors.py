"""Check the 33 low-sample Blender reopen renders against the Windows gallery."""
from PIL import Image
from pathlib import Path
import numpy as np,json
base=Path(__file__).resolve().parents[1]
def read(path):
    with Image.open(path) as image:
        return np.asarray(image.convert('RGB').resize((480,360),Image.Resampling.LANCZOS),float)
summary={}
for key in json.loads((base/'engine/rugs.json').read_text()):
    for light in ['overcast','evening','sunny']:
        out=f'{key}-{light}'
        a=read(base/'checks'/f'packed-{out}.png')
        b=read(base/'rug-studio/dist/images'/f'{key}__windows__{light}.jpg')
        # The reduced image is denoised at eight samples. Compare broad regions.
        diff=a-b
        patch=diff[258:277,198:251]
        summary[out]={'frame_abs':round(float(abs(diff).mean()),3),'mean_bias':diff.mean((0,1)).round(3).tolist(),
            'rug_bias':patch.mean((0,1)).round(3).tolist()}
for metric in ['frame_abs','mean_bias','rug_bias']:
    v=[(float(np.max(np.abs(x[metric]))),k) for k,x in summary.items()]
    print(metric,'average',round(sum(r[0] for r in v)/len(v),3),'highest',max(v))
assert len(summary)==33
assert all(v['frame_abs']<9 for v in summary.values())
assert all(max(map(abs,v['mean_bias']))<7 for v in summary.values())
(base/'checks/packed-checks.json').write_text(json.dumps(summary,indent=2)+'\n')
