"""把分镜格与剧本估读点排成 24 fps 字幕预演。需 Pillow、FFmpeg。"""
from pathlib import Path
from functools import lru_cache
import os
import re
import subprocess
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
font = os.environ.get('CJK_FONT', '/System/Library/Fonts/STHeiti Medium.ttc')
@lru_cache(None)
def face(n):
    return ImageFont.truetype(font, n)

cuts = [0, 2.5, 7, 13, 15, 22, 32, 33.5, 35, 43, 48, 58, 68]
# 最后报价后才揭示大笑格。前面重复使用路口及伞下反应。
beats = [
    (0,0), (2.5,1), (7,2), (13,3), (14,4), (15,5),
    (24,12), (27,13), (28.5,14), (30.5,17),
    (32,6), (33.5,7), (35,8), (43,9), (48,15), (49,10),
    (58,9), (60.6,8), (62,16), (64.6,9), (66.5,11)
]
lines = [(float(s), role, line) for s, role, line in re.findall(
    r'^- ([\d.]+)　(.*?)　(.+)$', (BASE/'script.md').read_text(), re.M)]
notes = {0:'檐下试雨', 7:'笑容僵住', 13:'跑出屋檐', 14:'低头钻进伞下', 20:'伞悄悄往左偏', 28:'鲸鱼屈肘，让她挽稳',
         32:'包口一歪',33.5:'啪嗒',35:'两人低头',47:'转过脸，偷偷笑',48:'捡起伞，发现走过了路口',
         62:'伞柄上的价签晃了一下',66.5:'笑得挂在她身上'}
art = []
for sheet in ['a.png','b.png']:
    board = Image.open(BASE/sheet).convert('RGB')
    w,h = board.size
    for k in range(6):
        x,y = k%3, k//3
        box = (round(x*w/3)+5, round(y*h/2)+5, round((x+1)*w/3)-5, round((y+1)*h/2)-5)
        tile = board.crop(box)
        tile.thumbnail((540,812), Image.Resampling.LANCZOS)
        art.append(tile)
for name in ['contact.png', 'insert.png']:
    strip = Image.open(BASE/name).convert('RGB')
    for k in range(3):
        view = strip.crop((round(k*strip.width/3),0,round((k+1)*strip.width/3),strip.height))
        view.thumbnail((540,812), Image.Resampling.LANCZOS)
        art.append(view)
assert len(lines)==30, len(lines)
def frame(t):
    page = Image.new('RGB',(540,960),'#151a30')
    draw = ImageDraw.Draw(page)
    index = max(i for i,s in enumerate(cuts) if s<=t)
    pic = art[next(k for s,k in reversed(beats) if s<=t)]
    page.paste(pic, ((540-pic.width)//2, 44+(812-pic.height)//2))
    draw.text((18,21),f'你带伞了吗？   /   {index+1:02}   雨天篇',font=face(18),fill='#ede8ff',anchor='lm')
    draw.text((522,21),f'{int(t)//60:02}:{int(t)%60:02}   /   01:08',font=face(17),fill='#b0bedd',anchor='rm')
    for s,label in notes.items():
        if s<=t<s+(1 if s==13 else 1.8):
            draw.text((270,905),label,font=face(24),anchor='mm',fill='#adbbd6')
    for i,(s,name,line) in enumerate(lines):
        end = min(lines[i+1][0]-.12 if i+1<len(lines) else 68,s+max(1.2,len(line)*.21+.45))
        if s<=t<end:
            draw.rectangle((0,856,540,952),fill='#151a30')
            draw.text((270,876),name,font=face(19),anchor='mm',fill='#e0adff' if name=='Gemini' else '#7fdaff')
            draw.text((270,919),line,font=face(min(33,508//len(line))),anchor='mm',fill='white')
    draw.rectangle((0,955,int(540*t/68),959),fill='#99dacf')
    return page.tobytes()

# 预演只铺雨声及伞落地的两次碰撞，给反应留空。
sound = (
    "anoisesrc=color=pink:amplitude=0.14:duration=68:seed=32,highpass=f=650,"
    "lowpass=f=7400,volume='if(between(t,33.5,35.5),0.36,1)':eval=frame[r];"
    "anoisesrc=color=white:amplitude=0.45:duration=0.13:seed=5,lowpass=f=2300,"
    "afade=t=out:d=0.13,adelay=33500:all=1[clack];"
    "sine=f=390:d=0.085,afade=t=out:d=0.085,adelay=33660:all=1[tick];"
    "[r][clack][tick]amix=inputs=3:duration=first:normalize=0[a]"
)
with subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
       '-s','540x960','-r','24','-i','-','-filter_complex',sound,'-map','0:v','-map','[a]',
       '-c:a','aac','-c:v','libx264','-crf','17','-pix_fmt','yuv420p',
       '-movflags','+faststart',str(BASE/'umbrella.mp4')],stdin=subprocess.PIPE) as enc:
    for n in range(68*24):
        enc.stdin.write(frame(n/24))
    enc.stdin.close()
    assert enc.wait()==0
