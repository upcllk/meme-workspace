"""Rebuild the third act, previz comparison and continuous first three acts."""
from pathlib import Path
import os
import subprocess as sp

os.chdir(Path(__file__).resolve().parent)
def render(*args):
    sp.run(['ffmpeg','-v','error','-y','-filter_complex_threads','4',*args],check=True)

video = ['-r','24','-c:v','libx264','-threads','6','-crf','15','-preset','fast','-pix_fmt','yuv420p']
encode = [*video,'-c:a','aac','-b:a','192k','-movflags','+faststart']

# Episode timeline [548,924), in frames. Driver's second reference span begins
# at output index 72 and represents absolute frame 714. All ends exclusive.
names = ['Ask','Driver','Seat','Retort','Home']
cuts = [
    (0,4,61,''),                        # 548–604
    (1,1,63,''),                        # 605–666
    (2,0,56,''),                        # 667–722
    (1,81,106,'crop=1088:612:80:48,'),  # 723–747
    (3,2,88,''),                        # 748–833
    (4,0,90,''),                        # 834–923
]
assert sum(b-a for _,a,b,_ in cuts) == 376
def mirror(idx, y=132):
    # Driver POV. Use the passenger's live eyes and the same bezel as the first act.
    return [
        f'[{idx}:v]trim=start_frame=2:end_frame=13,setpts=PTS-STARTPTS,split[eyes][rain]',
        f"[eyes]crop=560:168:592:{y},hflip,scale=1040:312:flags=lanczos,setsar=1,format=yuva444p,"
        "geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='255*clip(39-hypot(max(abs(X-520)-482,0),max(abs(Y-156)-118,0)),0,1)'[glass]",
        "[rain]crop=324:424:8:38,scale=1280:720,setsar=1,gblur=sigma=30,"
        "eq=brightness=-0.23:saturation=0.76,drawbox=x=577:y=0:w=126:h=194:color=0x101326:t=fill,format=yuva444p[bg]",
        "color=c=0x121322:s=1080x352:r=24:d=0.5,format=yuva444p,"
        "geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='255*clip(56-hypot(max(abs(X-540)-485,0),max(abs(Y-176)-121,0)),0,1)'[bezel]",
        "[bg][bezel]overlay=100:169:shortest=1[frame]",
        "[frame][glass]overlay=120:189:shortest=1,setsar=1,format=yuv420p[mirror]",
    ]

def edit(guide):
    graph, args = [], []
    for name in names:
        if not guide and name == 'Retort':
            name = 'RetortV2'
        args.extend(['-i',('input/' if guide else 'shots/')+name+'.mp4'])
    parts=[]
    for i,(src,a,b,fx) in enumerate(cuts):
        if src==3 and not guide:
            graph.extend(mirror(src))
            parts.append('[mirror]')
            a=13
        parts.append(f'[c{i}]')
        if guide:
            fx=''
        graph.append(f'[{src}:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,'
                     f'{fx}scale=1280:720:flags=lanczos,setsar=1,format=yuv420p[c{i}]')
    graph.append(''.join(parts)+
                 f'concat=n={len(parts)}:v=1:a=0,settb=1/24,setpts=N[cut]')
    graph.append('[5:a]atrim=start=22.833333:end=38.5,asetpts=PTS-STARTPTS[mix]')
    args.extend(['-i','../previs/Mix.wav'])
    if guide:
        render(*args,'-filter_complex',';'.join(graph),'-map','[cut]','-map','[mix]',
               *encode,'Act3-Blender.mp4')
    else:
        graph.extend(['[cut]split[base][sub]','[sub]ass=act3.ass[title]','[mix]asplit[a][b]'])
        render(*args,'-filter_complex',';'.join(graph),'-map','[base]','-map','[a]',
               *encode,'RainPool-03-clean.mp4','-map','[title]','-map','[b]',*encode,'RainPool-03.mp4')

if __name__ == '__main__':
    edit(True)
    edit(False)
    render('-i','Act3-Blender.mp4','-i','RainPool-03.mp4','-filter_complex',
           '[0:v]scale=960:540,setsar=1[left];[1:v]scale=960:540,setsar=1[right];'
           '[left][right]hstack=shortest=1[v]','-map','[v]','-map','1:a',*video,
           '-c:a','copy','-movflags','+faststart','RainPool-03-compare.mp4')
    render('-i','../act1/RainPool-01.mp4','-i','../act2-motion/Motion.mp4',
           '-i','RainPool-03.mp4','-i','../previs/Mix.wav','-filter_complex',
           '[0:v][1:v][2:v]concat=n=3:v=1:a=0,settb=1/24,setpts=N[v];'
           '[3:a]atrim=end=38.5,asetpts=PTS-STARTPTS[a]',
           '-map','[v]','-map','[a]',*encode,'RainPool-01-03.mp4')
