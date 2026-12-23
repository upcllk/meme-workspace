"""Make an alternate 299-frame edit, leaving the original cut untouched."""
from pathlib import Path
import os
import subprocess as sp

os.chdir(Path(__file__).resolve().parent)
def render(*args):
    sp.run(['ffmpeg','-v','error','-y','-filter_complex_threads','4',*args],check=True)

video = ['-r','24','-c:v','libx264','-threads','6','-crf','15','-preset','fast','-pix_fmt','yuv420p']
encode = [*video,'-c:a','aac','-b:a','192k','-movflags','+faststart']
# Source, inclusive in, exclusive out, optional crop. No cuts within either gesture.
cuts = [
    (0, 0, 38, ''),
    (1, 38, 72, 'crop=704:396:0:136,'),
    (1, 72, 109, ''),
    (2, 2, 79, ''),
    (3, 0, 34, ''),
    (2, 113, 144, 'crop=1024:576:112:32,'),
    (4, 8, 56, ''),
]
assert sum(b-a for _,a,b,_ in cuts) == 299
graph = []
for idx,(src,a,b,fx) in enumerate(cuts):
    graph.append(f'[{src}:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,'
                 f'{fx}scale=1280:720:flags=lanczos,setsar=1,format=yuv420p[c{idx}]')
graph += [''.join(f'[c{i}]' for i in range(len(cuts))) +
          f'concat=n={len(cuts)}:v=1:a=0,settb=1/24,setpts=N,split[base][sub]',
          '[sub]ass=../act2/act2.ass[title]',
          '[5:a]atrim=start=10.375:end=22.833333,asetpts=PTS-STARTPTS,asplit[a][b]']
render('-i','shots/Raise.mp4','-i','../act2/shots/Passenger.mp4','-i','../act2/shots/Driver.mp4',
       '-i','../act2/shots/Reply.mp4','-i','shots/Lower.mp4','-i','../previs/Mix.wav',
       '-filter_complex',';'.join(graph),
       '-map','[base]','-map','[a]',*encode,'Motion-clean.mp4',
       '-map','[title]','-map','[b]',*encode,'Motion.mp4')

# Show the same moments in sync at normal speed, then at half speed.
# Row labels are part of the comparison reel only.
font = (Path(os.environ['WINDIR'])/'Fonts'/'msyhbd.ttc').as_posix().replace(':',r'\:')
def label(text):
    return (f"drawtext=fontfile='{font}':text='"+text+
            "':fontcolor=white:fontsize=25:x=18:y=16:box=1:boxborderw=8:boxcolor=black@0.60")

graph = []
for i,caption in enumerate(['原版','新版']):
    graph.append(f'[{i}:v]split[ra{i}][lo{i}]')
    graph.append(f'[ra{i}]trim=end_frame=56,setpts=PTS-STARTPTS[up{i}]')
    graph.append(f'[lo{i}]trim=start_frame=251:end_frame=299,setpts=PTS-STARTPTS[dn{i}]')
    graph.append(f'[up{i}][dn{i}]concat=n=2:v=1:a=0,scale=960:540,setsar=1,'
                 +label(caption)+f'[side{i}]')
graph.extend(['[side0][side1]hstack=shortest=1,settb=1/24,setpts=N,split[normal][slow]',
              '[slow]setpts=2*PTS,fps=24,tpad=stop_mode=clone:stop=2,trim=end_frame=208,'
              +label('半速回放').replace('x=18','x=(w-text_w)/2')+'[replay]',
              '[normal][replay]concat=n=2:v=1:a=0,settb=1/24,setpts=N[v]',
              '[1:a]asplit[x][y]',
              '[x]atrim=end=2.333333,asetpts=PTS-STARTPTS,afade=t=out:st=2.26:d=0.07[up]',
              '[y]atrim=start=10.458333:end=12.458333,asetpts=PTS-STARTPTS[dn]',
              '[up][dn]concat=n=2:v=0:a=1,apad,atrim=end=13[a]'])
render('-i','../act2/RainPool-02-clean.mp4','-i','Motion-clean.mp4',
       '-filter_complex',';'.join(graph),'-map','[v]','-map','[a]',*encode,'Compare.mp4')

# Frame-matched view of both uncut Blender references and both complete model takes.
rows = []
for idx, title in enumerate(['Blender','Tela H3']):
    rows.append(f'[{idx}:v][{idx+2}:v]concat=n=2:v=1:a=0,settb=1/24,setpts=N,'
                'scale=960:540,setsar=1,'+label(title)+f'[pair{idx}]')
rows.append('[pair0][pair1]hstack=shortest=1[v]')
render('-i','input/Raise.mp4','-i','shots/Raise.mp4','-i','input/Lower.mp4','-i','shots/Lower.mp4',
       '-filter_complex',';'.join(rows),'-map','[v]','-an',*video,'-movflags','+faststart','Guide.mp4')
