"""Composite Blender road video behind two hand-tracked Tela H3 performances."""
from pathlib import Path
import numpy as np
import cv2 as cv
from lens import blur, encode, finish, here, cache
from holdout import side, rear, smooth

h,w=640,688
Y,X=np.mgrid[:h,:w].astype('f')
def glass(f,street,src,lower):
    # Restore the fine water highlights and the meniscus above the sill.
    gray=cv.cvtColor(src,cv.COLOR_BGR2GRAY).astype('f')
    pin=cv.morphologyEx(gray,cv.MORPH_TOPHAT,cv.getStructuringElement(cv.MORPH_ELLIPSE,(9,9)))
    pin=np.clip((pin-10)*1.13,0,215)
    pin*=smooth((gray-92)/111)
    # A second, moving layer of beads in focus at the glass, behind the passenger.
    rng=np.random.default_rng(131 if lower else 702)
    height=np.zeros_like(gray)
    for i in range(230):
        x,y=rng.integers(0,w),rng.integers(-70,620)
        rad=rng.choice([1,1,1,1,2,2,3,4])
        speed=rng.uniform(.25,1.55) if i<53 else 0
        y+=speed*f
        x+=.14*speed*f
        length=rad+speed*3.7
        cv.ellipse(height,(int(x*8),int(y*8)),(int(rad*8),int(length*8)), -10,0,360,
                   float(rng.uniform(.25,.95)),-1,shift=3)
    height=blur(height,.68)
    dx=cv.Sobel(height,-1,1,0)
    dy=cv.Sobel(height,-1,0,1)
    c=street.astype('f')
    broken=cv.remap(c,X+dx*4,Y+dy*6,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT)
    sheen=(np.maximum(0,-dy-dx*.53)*67+np.maximum(0,dy)*12)*(.52+c.mean(axis=2)/240)
    c=broken*(1-.28*height[:,:,None])
    c+=np.array([1,.94,.94],'f')*(pin+sheen)[:,:,None]
    return np.clip(c,0,255)

def take(path,start=0):
    r=cv.VideoCapture(str(path))
    if not r.isOpened():raise FileNotFoundError(path)
    if start:r.set(cv.CAP_PROP_POS_FRAMES,start)
    return r

def make(tag,offset,count,source):
    lower=tag!='Retort'
    lead=48 if tag=='Ask' else 0
    src=take(here.parent/source,offset)
    city=take(here/(tag+'-city.mp4'))
    back=take(here/(tag+'-rear.mp4'))
    out=encode(cache/(tag+'.mp4'),1248,704,q='8')
    mask=encode(cache/(tag+'-matte.mp4'),1248,704,q='9')
    for t in range(count):
        a,b,c=[cap.read()[1] for cap in (src,city,back)]
        if t==0 or (not lower and t==45):base=a.copy()
        orig=a[:h,:w]
        plate=glass(t+lead,b,orig,lower)
        alpha=side((56+t if lead else offset+t),lower,a,base)
        rear_alpha=rear((56+t if lead else offset+t),lower)
        matte=np.zeros_like(a)
        matte[:h,:w]=np.rint(alpha[:,:,None]*255).astype('uint8')
        matte[:280,900:]=np.rint(rear_alpha[:,:,None]*255).astype('uint8')
        mask.stdin.write(matte.tobytes())
        orig[:]=np.rint(orig+(plate-orig)*alpha[:,:,None]).astype('uint8')
        cabin=a[:280,900:]
        rear_plate=c[:,6:354].astype('f')*np.array([1,.88,.86],'f')+[6.,0.,0.]
        cabin[:]=np.clip(cabin+(rear_plate-cabin)*rear_alpha[:,:,None]*.91,0,255).astype('uint8')
        # Diffuse light from moving highlights on the polished window ledge.
        ref=cv.resize(cv.GaussianBlur(b[315:464],(0,0),18),(688,1)).astype('f')
        rim=580-X*.31
        shine=.27*np.exp(-((Y-rim-29)/14)**2)*smooth((468-X)/70)
        if lower and not lead:shine*=smooth((t-13)/4)
        else:shine*=smooth((320-X)/40)
        orig[:]=np.clip(orig+shine[:,:,None]*(ref-106),0,255).astype('uint8')
        out.stdin.write(a.tobytes())
    for v in src,city,back:v.release()
    finish(out)
    finish(mask)

if __name__=='__main__':
    make('Lower',8,48,'act2-motion/shots/Lower.mp4')
    make('Ask',4,57,'act3/shots/Ask.mp4')
    make('Retort',2,86,'act3/shots/RetortV2.mp4')
