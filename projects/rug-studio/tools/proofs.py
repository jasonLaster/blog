"""Check full matrices and make local contact sheets of the site outputs."""
from pathlib import Path
import sys
from PIL import Image,ImageOps,ImageDraw
base=Path(__file__).resolve().parents[1]
rugs=['navy','charcoal','gray','tan','current']
lights=['sunny','overcast','evening']
def sheet(key,files,width=300,ratio=None):
    seen=set()
    import hashlib
    for index,path in enumerate(files):
        im=Image.open(path).convert('RGB')
        dig=hashlib.sha256(im.tobytes()).digest()
        assert dig not in seen, (key,path)
        seen.add(dig)
        if not index:
            h=int(width*(ratio or im.height/im.width))
            result=Image.new('RGB',(width*len(rugs),(h+24)*len(lights)),'#fafaf7')
            draw=ImageDraw.Draw(result)
        x,y=(index%len(rugs))*width,(index//len(rugs))*(h+24)
        view=ImageOps.contain(im,(width,h),Image.Resampling.LANCZOS)
        result.paste(view,(x+(width-view.width)//2,y+24))
        draw.text((x+6,y+6),rugs[index%len(rugs)]+'  /  '+lights[index//len(rugs)],fill='#132a2a')
    result.save(base/'checks'/(key+'.jpg'),quality=94)
if __name__=='__main__':
    for prefix,rugs in [('',rugs),('new-',['lahjarred','lahjarnavy','lahjargold','molly','waville','aevry'])]:
        for mode in sys.argv[1:] or ['plan','toward_kitchen','across_room','toward_entry','windows']:
            sheet(prefix+mode,[base/'rug-studio/dist/images'/f'{r}__{mode}__{l}.jpg' for l in lights for r in rugs],340)
