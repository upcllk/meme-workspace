"""Reassemble the two Tela shots from the local renders. Needs FFmpeg with libass."""
from pathlib import Path
import os
import subprocess as sp

os.chdir(Path(__file__).resolve().parent)
def run(*args):
    sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-filter_complex_threads','3',*args],check=True)
base=['-c:v','libx264','-threads','6','-crf','15','-preset','fast','-pix_fmt','yuv420p',
      '-c:a','aac','-b:a','192k','-movflags','+faststart']
# Keep the opening artwork intact on frame zero. Gentle camera push over the moving take.
# A 12-frame crop of the driver's eyes appears in the mirror before the dashboard angle.
graph="""[0:v]scale=1280:720:flags=lanczos,setsar=1,format=yuv444p,trim=end_frame=6,setpts=PTS-STARTPTS[art];
[1:v]scale=1280:720:flags=lanczos,setsar=1,format=yuv444p,trim=end_frame=206,setpts=PTS-STARTPTS[animated];
[animated][art]blend=all_expr='A*min(1,(N-1)/5)+B*max(0,1-(N-1)/5)':repeatlast=1:enable='lt(n,6)',
scale=3840:2160:flags=bicubic,zoompan=z='1+0.085*(1-cos(PI*on/205))/2':x='(iw-iw/zoom)*0.54':y='(ih-ih/zoom)*0.39':d=1:s=1280x720:fps=24,format=yuv420p,setsar=1[a];
[2:v]scale=1280:720:flags=lanczos,setsar=1,split=3[m][b][d];
[m]trim=end_frame=12,setpts=PTS-STARTPTS,crop=500:150:400:192,hflip,scale=1040:312,setsar=1,format=yuva444p,
geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='255*clip(39-hypot(max(abs(X-520)-482,0),max(abs(Y-156)-118,0)),0,1)'[glass];
[b]trim=end_frame=12,setpts=PTS-STARTPTS,crop=292:470:960:110,scale=1280:720,setsar=1,gblur=sigma=35,
eq=brightness=-0.22:saturation=0.74,drawbox=x=577:y=0:w=126:h=194:color=0x101326:t=fill,format=yuva444p[bg];
color=c=0x121322:s=1080x352:r=24:d=0.5,format=yuva444p,
geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='255*clip(56-hypot(max(abs(X-540)-485,0),max(abs(Y-176)-121,0)),0,1)'[bezel];
[bg][bezel]overlay=100:169:shortest=1[frame];
[frame][glass]overlay=120:189:shortest=1,setsar=1,format=yuv420p[mirror];
[d]trim=start_frame=12:end_frame=43,setpts=PTS-STARTPTS,format=yuv420p[reply];
[a][mirror][reply]concat=n=3:v=1:a=0,fps=24,split[clean][sub];
[sub]ass=act1.ass[title];
[3:a]atrim=end=10.375,asetpts=PTS-STARTPTS,asplit[s1][s2]"""
run('-loop','1','-framerate','24','-t','0.25','-i','input/RP-Rain.png','-i','shots/Rain.mp4',
    '-i','shots/Driver.mp4','-i','../previs/Mix.wav','-filter_complex',graph,
    '-map','[clean]','-map','[s1]',*base,'RainPool-01-clean.mp4',
    '-map','[title]','-map','[s2]',*base,'RainPool-01.mp4')
run('-t','10.375','-i','../previs/RainPool.mp4','-i','RainPool-01.mp4',
    '-filter_complex','[0:v]scale=960:540[left];[1:v]scale=960:540[right];[left][right]hstack=shortest=1[v]',
    '-map','[v]','-map','1:a',*base[:10],'-c:a','copy','-movflags','+faststart','RainPool-01-compare.mp4')
