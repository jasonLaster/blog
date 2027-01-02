import numpy as np,json,sys
from PIL import Image
from pathlib import Path
root=Path(__file__).absolute().parents[1]
def stats(test,ref,cam,w=1000):
    a=np.asarray(Image.open(test).convert('RGB'),float)/255
    b=np.asarray(Image.open(ref).convert('RGB').resize((a.shape[1],a.shape[0]),Image.Resampling.LANCZOS),float)/255
    iy,ix=np.meshgrid(np.arange(a.shape[0]),np.arange(a.shape[1]),indexing='ij')
    dx=((ix+.5)/a.shape[1]*2-1-cam['u'])*cam['t']*cam['aspect']
    dy=(1-(iy+.5)/a.shape[0]*2-cam['v'])*cam['t']
    ray=np.array(cam['forward'])+dx[:,:,None]*cam['right']+dy[:,:,None]*cam['up']
    eye=np.array(cam['eye'])
    world=eye-ray*(eye[2]/ray[:,:,2,None])
    x,y,z=world.transpose(2,0,1)
    view=-ray/np.linalg.norm(ray,axis=2)[:,:,None]
    half=view+np.array([-.8192,-.2195,.52992])
    half/=np.linalg.norm(half,axis=2)[:,:,None]
    tight=(x>.45)&(x<3.38)&(y>.13)&(y<4.76)&((x<.83)|(x>3.13)|(y<.85)|(y>3.75))& (ray[:,:,2]<0)
    tight&=~((x<.83)&(y>1.95)&(y<3.3))
    tight&=~((x<.75)&(y<.92))
    lm=a[:,:,1]
    print('patches',tight.sum(),'green avg',round(lm[tight].mean()*255),round(b[:,:,1][tight].mean()*255))
    mask=tight
    maxx,maxy=np.unravel_index(np.argmax(b[:,:,1]*mask),mask.shape)
    print('brightest',maxx,maxy,world[maxx,maxy,:].round(3),a[maxx,maxy,:].round(2),b[maxx,maxy,:].round(2))
    for y0 in ([4.35,4.18,4.05,3.9,3.775,3.65,3.5,3.25,1.7,.75,.5,.36] if eye[1]>1 else [.0,.2,.35,.55,.7,.85]):
        s=''
        for x0 in [.55,.75,1.,1.25,1.5,1.75,2.,2.25,2.5,2.75,3.,3.25]:
            region=tight&(abs(x-x0)<.05)&(abs(y-y0)<.045)
            if region.sum()<3:s+='       -';continue
            ab,bb=[round(im[:,:,1][region].mean()*255) for im in [a,b]]
            s+=f'{ab:4}/{bb:<3}'
        print(f'y={y0:5.2f} '+s)
    return a,b
if __name__=='__main__':
    cam=json.load(open('tools/windows.json'))
    stats(sys.argv[1],sys.argv[2],cam)
