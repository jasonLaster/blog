from PIL import Image,ImageDraw
import sys
out=Image.new('RGB',(1060,660),'white')
for i,kind in enumerate(sys.argv[1:]):
 im=Image.open('checks/seams-'+kind+'.png');x=i%2*530;y=i//2*330
 ImageDraw.Draw(out).text((x+5,y+3),kind,fill='black')
 out.paste(im.crop((202,0,413,309)),(x,y+18));out.paste(im.crop((588,0,903,309)),(x+213,y+18))
out.save('checks/seams-qa.png')
