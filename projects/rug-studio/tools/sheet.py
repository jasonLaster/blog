from PIL import Image,ImageOps,ImageDraw
from pathlib import Path
import sys
args=sys.argv[1:];out,columns,size,*ins=args
columns=int(columns);w,h=map(int,size.split('x'))
dest=Image.new('RGB',(columns*w,((len(ins)+columns-1)//columns)*(h+18)),'#eeeeef')
d=ImageDraw.Draw(dest)
for idx,f in enumerate(ins):
    im=Image.open(f).convert('RGB')
    x=idx%columns*w;y=idx//columns*(h+18)
    im=ImageOps.contain(im,(w,h),Image.Resampling.LANCZOS)
    dest.paste(im,(x+(w-im.width)//2,y+18))
    d.text((x+6,y+2),Path(f).stem,fill='#25373d')
dest.save(out,quality=95)
