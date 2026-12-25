"""Decode exports and compare traffic direction separately from glass droplets."""
import re
from pathlib import Path
from subprocess import run,check_output
import av
import cv2 as cv
import numpy as np

root=Path(__file__).resolve().parent
cv.setNumThreads(3)
exports={'Review':(1280,720,216),'Compare':(1920,540,216),
         'RainPool-01-03-Glass':(1280,720,924),'Lower':(1280,720,48),'Retort':(1280,720,86)}
for name,count in [('Lower',48),('Retort',86),('Ask',57)]:
    exports[name+'-rear']=(384,280,count)
    exports[name+'-city']=(688,640,count)

def pcm(file):
    return np.frombuffer(check_output(['ffmpeg','-v','error','-i',str(file),'-vn','-ar','44100',
                                       '-ac','1','-f','f32le','-']),dtype='<f4')

def measure(file):
    # Sparse optical flow of softened lights rather than the high contrast drops.
    cap=cv.VideoCapture(str(file))
    shifts={}
    for start,end in [(500,604),(759,833)]:
        cap.set(1,start)
        for f in range(start,end+1):
            ok,a=cap.read()
            assert ok
            g=cv.GaussianBlur(cv.cvtColor(a[:554,:640],cv.COLOR_BGR2GRAY),(0,0),3.75)
            if f>start:
                p=cv.goodFeaturesToTrack(prev[25:374,25:267],110,.006,6)+np.float32([25,25])
                q,s,e=cv.calcOpticalFlowPyrLK(prev,g,p,None,winSize=(21,21),maxLevel=2)
                dx=(q-p)[(s==1)&(e<20),0]
                assert len(dx)>=4
                shifts[f-1]=float(np.median(dx))
            prev=g
    cap.release()
    return shifts

def check():
    for name,spec in exports.items():
        path=root/(name+'.mp4')
        with av.open(str(path)) as f:
            v=f.streams.video[0]
            assert (v.width,v.height,v.frames)==spec and v.average_rate==24
            assert abs(v.duration*v.time_base-spec[2]/24)<.001
            if name.endswith(('-rear','-city')):
                assert not f.streams.audio
            else:
                a=f.streams.audio[0]
                assert abs(a.duration*a.time_base-spec[2]/24)<.003
            print(name,spec)
        run(['ffmpeg','-v','error','-xerror','-i',str(path),'-f','null','-'],check=True)
    film=root/'RainPool-01-03-Glass.mp4'
    master=pcm(root.parent/'previs/Mix.wav')
    for name,start,end in [('RainPool-01-03-Glass',0,924),('Lower',500,548),('Retort',748,834)]:
        samples=master[start*44100//24:end*44100//24]
        track=pcm(root/(name+'.mp4'))[:len(samples)]
        corr=np.corrcoef(samples,track)[0,1]
        print(name,'audio',round(corr,5))
        assert corr>.98
    old=measure(root.parent/'act3/RainPool-01-03.mp4')
    new=measure(film)
    def speed(d,a,b):
        return np.median([d[i] for i in range(a,b)])
    for start,end in [(506,524),(525,547),(545,551),(548,604),(759,783),(784,833)]:
        oldx,newx=speed(old,start,end),speed(new,start,end)
        print(start,end,'median horizontal px/frame',round(oldx,2),'->',round(newx,2))
        assert newx>.5
    for start,end in [(500,604),(759,833)]:
        minimum=min(speed(new,i,i+6) for i in range(start,end-5))
        print(start,end,'min 6-frame median',round(minimum,3))
        assert minimum>.3
    for doc in root.glob('*.md'):
        body=doc.read_text(encoding='utf8')
        assert not re.search(r'[a-zA-Z]:[\\/]',body)
        for link in re.findall(r'\]\(([^)]+)\)',body):
            assert (root/link).exists(),link
if __name__=='__main__':
    check()
