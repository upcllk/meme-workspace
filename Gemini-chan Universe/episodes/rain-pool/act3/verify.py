"""Run after assemble.py. Requires PyAV and FFmpeg."""
from pathlib import Path
import os
import json
import re
import subprocess
import wave
import av
import numpy as np

os.chdir(Path(__file__).resolve().parent)
plan = json.loads(Path('plan.json').read_text(encoding='utf8'))
exports = {
    'RainPool-03.mp4': (1280,720,376),
    'RainPool-03-clean.mp4': (1280,720,376),
    'Act3-Blender.mp4': (1280,720,376),
    'RainPool-03-compare.mp4': (1920,540,376),
    'RainPool-01-03.mp4': (1280,720,924),
}
for name, cfg in plan.items():
    ui = json.loads(Path(name+'.json').read_text(encoding='utf8'))
    api = json.loads(Path(name+'.api.json').read_text(encoding='utf8'))
    nodes = {n['id']: n for n in ui['nodes']}
    assert len({link[0] for link in ui['links']}) == len(ui['links'])
    for idx, src, slot, dst, port, kind in ui['links']:
        assert idx in nodes[src]['outputs'][slot]['links']
        target = nodes[dst]['inputs'][port]
        assert target['link'] == idx
        if str(dst) in api:
            assert api[str(dst)]['inputs'][target['name']] == [str(src),slot]
    assert api['4']['inputs']['reference_video'] == ['60',0]
    assert api['4']['inputs']['source_audio'] == ['58',0]
    assert api['4']['inputs']['lock_first_frame'] == ['3',0]
    assets = cfg.get('reuse',name)
    if 'last' in cfg:
        assert api['4']['inputs']['lock_last_frame'] == ['59',0]
        assert api['59']['inputs']['image'] == nodes[59]['widgets_values'][0] == cfg['last']
        assert (Path('input')/cfg['last']).is_file()
    else:
        assert 'lock_last_frame' not in api['4']['inputs']
    assert nodes[2]['widgets_values'][0] == api['2']['inputs']['value'] == cfg['prompt']
    for i,k,ext in [(3,'image','.png'),(60,'file','.mp4'),(58,'audio','.wav')]:
        filename = api[str(i)]['inputs'][k]
        assert nodes[i]['widgets_values'][0] == filename == assets+ext
        assert (Path('input')/filename).is_file()
    for i in [10,15]:
        assert nodes[i]['widgets_values'][1] == api[str(i)]['inputs']['seed'] == cfg['seed']
    count = sum(b-a for a,b in cfg['spans'])
    assert round(api['19']['inputs']['value']*24) == count
    with wave.open('input/'+assets+'.wav','rb') as wav:
        assert wav.getframerate()==48000 and wav.getnframes()==2000*count
    exports['input/'+assets+'.mp4']=(640,360,count)
    exports['shots/'+name+'.mp4']=(1248,704,count)
    print(name, len(ui['links']), 'links OK')

for doc in Path('.').rglob('*.md'):
    body = doc.read_text(encoding='utf-8-sig')
    assert not re.search(r'[A-Za-z]:[\\/]', body)
    for link in re.findall(r'\]\(([^)]+)\)', body):
        assert (doc.parent/link).exists(),link

for path,(w,h,count) in exports.items():
    with av.open(path) as media:
        v=media.streams.video[0]
        assert (v.codec_context.width,v.codec_context.height)==(w,h)
        assert v.average_rate == 24 and v.frames==count,(path,v.frames,count)
        assert abs(v.duration*v.time_base-count/24)<.001
        assert bool(media.streams.audio) == (not path.startswith('input/'))
        if media.streams.audio:
            a=media.streams.audio[0]
            assert abs(a.duration*a.time_base-count/24)<.003,(path,float(a.duration*a.time_base))
        print(path,w,h,v.frames,round(float(v.duration*v.time_base),4))
    subprocess.run(['ffmpeg','-loglevel','error','-xerror','-i',path,'-f','null','-'],check=True)

def soundtrack(filename):
    data = subprocess.check_output(['ffmpeg','-v','error','-i',filename,'-vn',
                                    '-ac','1','-ar','44100','-f','f32le','-'])
    return np.frombuffer(data, dtype='<f4')

master = soundtrack('../previs/Mix.wav')
for path in ('Act3-Blender.mp4','RainPool-03.mp4','RainPool-03-clean.mp4',
             'RainPool-03-compare.mp4','RainPool-01-03.mp4'):
    a = 0 if path == 'RainPool-01-03.mp4' else 548
    ref = master[a*44100//24:924*44100//24]
    track = soundtrack(path)[:len(ref)]
    corr = np.corrcoef(track, ref)[0,1]
    print(path,'mix correlation',round(corr,5))
    assert corr > .98, path
