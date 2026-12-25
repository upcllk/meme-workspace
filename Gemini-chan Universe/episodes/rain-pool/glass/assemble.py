"""Keep the original mix, cue points and mirror cut. Run in the episode directory."""
from pathlib import Path
import os
import runpy
import subprocess as sp

here=Path(__file__).resolve().parent
cache=here.parent/'work'/'glass'
mirror=runpy.run_path(str(here.parent/'act3'/'assemble.py'))['mirror']
os.chdir(here)
def export(inputs,graph,video,audio,output,quality=15):
    args=['ffmpeg','-v','error','-y','-filter_complex_threads','5']
    for i in inputs:args.extend(['-i',str(i)])
    sp.run([*args,'-filter_complex',';'.join(graph),'-map',video,'-map',audio,
        '-r','24','-c:v','libx264','-crf',str(quality),'-preset','fast','-threads','6',
        '-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(output)],check=True)
def span(source,a,b,label):
    return f'[{source}:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,scale=1280:720:flags=lanczos,setsar=1[{label}]'
def sound(index,a,b,name='mix'):
    return f'[{index}:a]atrim=start_sample={a*44100//24}:end_sample={b*44100//24},asetpts=PTS-STARTPTS[{name}]'
mix='../previs/Mix.wav'
inputs=['../act1/RainPool-01.mp4','../act2-motion/Motion-clean.mp4','../act3/RainPool-03-clean.mp4',
        cache/'Lower.mp4',cache/'Ask.mp4',cache/'Retort.mp4',mix]
graph=[span(1,0,251,'lead'),span(3,0,48,'phone'),
       '[lead][phone]concat=n=2:v=1:a=0,settb=1/24,setpts=N,ass=../act2/act2.ass[second]',
       span(4,0,57,'turn'),span(2,57,200,'driver')]
# Retort is already trimmed to start on source frame 2.
mirror_graph=mirror(5)
mirror_graph[0]=mirror_graph[0].replace('start_frame=2:end_frame=13','start_frame=0:end_frame=11')
graph+=mirror_graph
graph+=[span(5,11,86,'outburst'),span(2,286,376,'home'),
        '[turn][driver][mirror][outburst][home]concat=n=5:v=1:a=0,settb=1/24,setpts=N,ass=../act3/act3.ass[third]',
        '[0:v][second][third]concat=n=3:v=1:a=0,settb=1/24,setpts=N[v]',sound(6,0,924)]
film='RainPool-01-03-Glass.mp4'
export(inputs,graph,'[v]','[mix]',film,14)
# In the review cut the driver's "me" is the setup for the reaction.
old='../act3/RainPool-01-03.mp4'
for name,start,end in [('Lower',500,548),('Retort',748,834)]:
    export([film,mix],[span(0,start,end,'v'),sound(1,start,end)],'[v]','[mix]',name+'.mp4')
def pair(index,name):
    return [span(index,500,605,name+'1'),span(index,723,834,name+'2'),
            f'[{name}1][{name}2]concat=n=2:v=1:a=0,settb=1/24,setpts=N[{name}]']
soundcut=[sound(2,500,605,'a'),sound(2,723,834,'b'),
          '[a]afade=t=out:st=4.334:d=0.04[fade];[b]afade=t=in:d=0.035[up];[fade][up]concat=n=2:v=0:a=1[mix]']
export([film,old,mix],pair(0,'new')+soundcut,'[new]','[mix]','Review.mp4')
font=(Path(os.environ['WINDIR'])/'Fonts'/'msyhbd.ttc').as_posix().replace(':',r'\:')
def label(source,caption,dest):
    return (f"[{source}]scale=960:540:flags=lanczos,drawtext=fontfile='{font}':text='{caption}':"
            f"x=24:y=21:fontsize=22:fontcolor=white:box=1:boxcolor=0x0B1228@0.76:boxborderw=9[{dest}]")
export([film,old,mix],pair(0,'new')+pair(1,'old')+soundcut+[
       label('old','原版','l'),label('new','新版  ／  Blender 外景','r'),
       '[l][r]hstack=inputs=2[v]'],'[v]','[mix]','Compare.mp4')
