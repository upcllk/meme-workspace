"""Optical finishing for the linear, underexposed Blender traffic pass."""
from pathlib import Path
import numpy as np
import cv2 as cv
import subprocess as sp
import sys

cv.setNumThreads(3)
here=Path(__file__).resolve().parent
cache=here.parent/'work'/'glass'
cache.mkdir(parents=True,exist_ok=True)
def blur(x,amount):
    if amount<5:return cv.GaussianBlur(x,(0,0),amount)
    low=cv.resize(x,None,fx=.25,fy=.25,interpolation=cv.INTER_AREA)
    return cv.resize(cv.GaussianBlur(low,(0,0),amount/4),x.shape[1::-1],interpolation=cv.INTER_CUBIC)
def disc(half):
    y,x=np.mgrid[-half:half+1,-half:half+1]
    d=np.hypot(x,y)
    k=np.clip(half-d+.4,0,1)*(1+.6*np.exp(-.5*((half-d-1)/1.5)**2))
    return (k/k.sum()).astype('f')
aperture=disc(14)
linear=np.arange(65536,dtype='f')/65535
linear=64*np.where(linear<.04045,linear/12.92,((linear+.055)/1.055)**2.4)
def lens(f,rear=False):
    name='rear' if rear else 'city'
    a=linear[cv.imread(str(cache/f'{name}-{f:04}.png'),cv.IMREAD_UNCHANGED)]
    # Scatter road glints vertically in the direction of the asphalt grooves.
    y,x=np.mgrid[:a.shape[0],:a.shape[1]].astype('f')
    rain=np.clip((y-363-.104*(x-344))/70,0,1)[:,:,None]
    streaks=cv.GaussianBlur(a,(9,101),2,sigmaY=22)
    a=a+rain*(streaks-a)*.77
    if rear: a=a*1.4+.027
    base=np.minimum(a,.4)
    high=a-base
    discpass=blur(cv.filter2D(high,-1,aperture),1.45)
    bloom=blur(high,18)*.072 + blur(high,46)*.048
    b=blur(base,3.2)*.70+discpass*.49+bloom
    b*=np.array([1.09,.88,1.21],dtype='f')
    b+=np.array([.033,.008,.009],dtype='f')
    b=np.maximum(b,0)
    b=np.maximum(b*1.21-.21*b.mean(axis=2,keepdims=True),.005)
    color=np.minimum(255,260*(1-np.exp(-b*1.45))**.5)
    return color.astype('uint8')
def encode(path,w,h,rate=24,q='10'):
    return sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24',
        '-s',f'{w}x{h}','-r',str(rate),'-i','-','-an','-c:v','libx264','-preset','fast',
        '-threads','5','-crf',q,'-pix_fmt','yuv420p','-movflags','+faststart',str(path)],stdin=sp.PIPE)
def finish(enc):
    enc.stdin.close()
    if enc.wait():raise RuntimeError('video encode failed')
if __name__=='__main__':
    test='--test' in sys.argv
    shots={'test':[500,518,540,748,775,827]} if test else {'Lower':range(500,548),'Ask':range(548,605),'Retort':range(748,834)}
    for shot,seq in shots.items():
        if '--ask' in sys.argv and shot!='Ask':continue
        enc=encode((cache if test else here)/(shot+'-city.mp4'),688,640,q='8')
        for f in seq:
            enc.stdin.write(lens(f).tobytes())
        finish(enc)
        enc=encode((cache if test else here)/(shot+'-rear.mp4'),384,280,q='8')
        for f in seq:
            enc.stdin.write(lens(f,True).tobytes())
        finish(enc)
