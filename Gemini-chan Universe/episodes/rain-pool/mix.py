"""Build dialogue, practical effects, cue sheet and subtitles from the approved takes."""
from pathlib import Path
import re, wave, json, os
import av
import numpy as np

os.chdir(Path(__file__).resolve().parent)
R=44100
FPS=24
rng=np.random.default_rng(624)
def write(path,a):
    with wave.open(path,'wb') as w:
        w.setparams((a.ndim,2,R,0,'NONE','NONE'))
        w.writeframes((np.clip(a,-1,1)*32760).astype('<i2').tobytes())
def pad(t): return round(t*R)
def axis(t): return np.arange(pad(t))/R
def read(i):
    with av.open('audio/lines/%02d.mp3'%i) as f:
        assert f.streams.audio[0].cctx.rate==R
        x=np.concatenate([a.to_ndarray()[0] for a in f.decode(audio=0)])
    active=np.where(abs(x)>max(.003,abs(x).max()*.022))[0]
    x=x[max(0,active[0]-pad(.048)):active[-1]+pad(.074)]
    rms=np.sqrt(np.mean(x[abs(x)>.008]**2))
    x=x*min(.84/max(abs(x)),.152/rms)
    return x
def stamp(fr):
    t=round(fr*100/FPS)
    return f'0:{t//6000:02}:{t//100%60:02}.{t%100:02}'

tags={2:'casual, questioning',3:'wistful, softly',6:'dry, slightly impatient',8:'deadpan',
9:'suddenly puzzled',10:'casual',11:'confused',12:'cheerful, matter-of-fact',
14:'slightly annoyed, speaking quickly',15:'casual',16:'baffled, annoyed',17:'flat, relaxed',
18:'brisk, friendly',19:'casual reminder'}
gaps=[1.35,.32,.41,.53,1.03,.34,.29,.32,2.03,.34,1.14,.42,.91,.33,1.48,.39,.37,1.23,1.46,.38,.50]
ass="""[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: 大肥鱼,Microsoft YaHei,44,&H00FFF3D8,&H00FFFFFF,&H0020130C,&H8809050D,-1,0,0,0,100,100,1,0,1,3,2,2,48,48,39,1
Style: 哈基米,Microsoft YaHei,44,&H00D4F0FF,&H00FFFFFF,&H0020130C,&H8809050D,-1,0,0,0,100,100,1,0,1,3,2,2,48,48,39,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
lines=re.findall(r'^\*\*(.*?)\*\*\s+(.+)$',Path('script.md').read_text('utf8'),re.M)
assert len(lines)==len(gaps)
clips=[];cues=[];end=0
for i,(who,line) in enumerate(lines,1):
    x=read(i)
    start=end+round(FPS*gaps[i-1])
    end=start+round(len(x)*FPS/R)
    text=re.sub(r'^\[.*?\]\s*','',line)
    level=[round(min(1,np.sqrt(np.mean(y**2))/.131),2) for y in np.array_split(x,end-start)]
    cues.append(dict(i=i,actor=who,line=text,start=start,end=end,mouth=[round(float(v),2) for v in level],
                     prompt=('['+tags[i]+'] ' if i in tags else '')+line,
                     speed=1.10 if i==1 else 1.06 if i in (3,17,21) else 1.15))
    clips.append((start,x))
    print('%02d  %05.2f - %05.2f'%(i,start/FPS,end/FPS),text)
    # Keep each caption to a single line, revealing the second clause with the voice.
    punct={3:'，',5:'！',6:'。',10:'。',14:'。'}.get(i)
    cut=text.index(punct)+1 if punct else None
    bits=[text[:cut],text[cut:]] if cut else [text]
    split={3:.61,5:.64,6:.71,10:.25,14:.41}.get(i)
    a=start
    for j,part in enumerate(bits):
        b=start+round((end-start)*split) if j==0 and cut else end+(0 if i==21 else 3)
        ass+=f'Dialogue: 0,{stamp(a)},{stamp(b)},{who},,0,0,0,,{part.strip("，。")}\n'
        a=b
N=end+2
Path('previs/dialogue.ass').write_text(ass,'utf-8-sig')
Path('previs/timing.json').write_text(json.dumps(dict(fps=FPS,frames=N,model='s3-pro-free',
              voices={'哈基米':'0a42cea0961a418583a6f3d583d16e72','大肥鱼':'fe50cdf3040449298470d58ff0991e1d'},lines=cues),ensure_ascii=False,indent=1),'utf8')
def sec(i,last=False):return cues[i-1]['end' if last else 'start']/FPS
def add(dst,t,x):
    a=pad(t);n=min(len(x),len(dst)-a)
    if n>0:dst[a:a+n]+=x[:n]
voice=np.zeros(pad(N/FPS))
for start,x in clips:add(voice,start/FPS,x)
write('audio/Dialogue.wav',voice)
T=axis(N/FPS)
def noise(dt,lo,hi):
    n=pad(dt)
    h=np.fft.rfftfreq(n,1/R)
    s=np.fft.irfft(np.fft.rfft(rng.normal(size=n))*(1-np.exp(-(h/lo)**2))*np.exp(-(h/hi)**2),n=n)
    return s/s.std()
def bed():
    a=noise(N/FPS,260,5700)*.006+noise(N/FPS,170,1250)*.009
    for t in rng.uniform(0,N/FPS,int(N*1.8)):
        z=axis(.07);f=rng.uniform(450,3200)
        add(a,t,rng.uniform(.004,.023)*(.46*np.sin(6.28*z*f)+rng.normal(size=len(z)))*np.exp(-z*255))
    return a
amb=np.column_stack([bed(),bed()])
drive=np.interp(T,[0,sec(15)-2,sec(15)-.45,N/FPS],[1,1,0,0])
amb+=(drive*(.012*noise(N/FPS,35,230)+.008*np.sin(6.283*(66*T+.4*np.sin(3*T)))))[:,None]
fx=np.zeros_like(T)
def hit(t,f,vol=.14,d=.15):
    z=axis(d)
    add(fx,t,vol*(.54*noise(d,f*.4,f*2.3)+np.sin(6.28*z*f*(1-.24*z/d)))*np.exp(-z*6/d))
for t,f,d in [(sec(5)-.56,250,.15),(sec(8,1)+.48,180,.17),(sec(15)-.9,103,.31),(sec(15)-.42,1800,.08),
              (sec(15)-.32,510,.11),(sec(18)-.49,330,.1),(sec(18,1)+.19,128,.35),(sec(19)-.19,345,.15)]:
    hit(t,f,.10,d)
for j in range(6):hit(sec(15)-.84+j*.034,590+j*90,.048,.038)
for j in range(9):hit(sec(18)-.81+j*.057,rng.uniform(2200,4500),.053,.24)
# Original minor piano figure. Both entrances start on the same notes.
p=np.zeros(pad(14))
for j,notes in enumerate([(45,52,60,76),(71,),(72,),(64,),(41,48,57,69),(64,),(60,),(72,),
                          (43,50,59,71),(67,),(64,),(62,),(40,47,56,64),(59,),(64,),(71,) ]):
    for k,m in enumerate(notes):
        f=440*2**((m-69)/12)
        z=axis(4.2);a=np.zeros_like(z)
        for h,q in enumerate([1,.46,.24,.16,.07,.045,.02],1):
            hz=f*h*np.sqrt(1+.00016*h*h)
            a+=q*(np.sin(6.283185*z*hz)+.65*np.sin(6.283185*z*hz*1.0016))*np.exp(-z*(.85+.52*h+f/940))
        a*=np.minimum(1,z*160)*np.minimum(1,(4.2-z)*6)
        add(p,j*.68+k*.032,a*(.027 if m>=64 else .015))
for delay in [.123,.219,.301,.457,.543,.72,.83]:p[pad(delay):]+=p[:-pad(delay)]*.11
for n,start,stop in [(1,.40,sec(4,1)),(2,sec(8,1)+.98,sec(12,1))]:
    a=p[:pad(stop-start)].copy()
    a[-320:]*=np.linspace(1,0,320)
    for ch in range(2):add(amb[:,ch],start,a)
amb+=fx[:,None]
stop=pad(end/FPS)
amb[stop-pad(.014):stop]*=np.linspace(1,0,pad(.014))[:,None]
amb[stop:]=0
mix=amb+voice[:,None]
write('previs/Mix.wav',mix*.90/max(.8,abs(mix).max()))
print(N,'frames',N/24,'seconds')
