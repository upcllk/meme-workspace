"""Build the local Tela H3 graph pairs and dialogue tracks. Run after motion.py."""
from pathlib import Path
import json, sys, uuid, wave
import subprocess as sp
import numpy as np

root = Path(__file__).resolve().parent
inputs = root/'input'
config = json.loads((root/'plan.json').read_text(encoding='utf8'))
timing = json.loads((root.parent/'previs/timing.json').read_text(encoding='utf8'))
master = np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',
    str(root.parent/'audio/Dialogue.wav'),'-ar','48000','-ac','1','-f','s16le','-']),dtype='<i2')
for name in (sys.argv[1:] or list(config)):
    info = config[name]
    assets = info.get("reuse",name)
    frames = sum(b-a for a,b in info['spans'])
    if 'source' in info and assets == name:
        src,f = info['source']
        sp.run(['ffmpeg','-v','error','-y','-i',str(root/src),'-vf',f"select='eq(n,{f})'",
                '-frames:v','1',str(inputs/(assets+'.png'))],check=True)
    assert (inputs/(assets+'.png')).exists()
    track = np.zeros_like(master)
    for i in info['speech']:
        row = timing['lines'][i-1]
        a,b = row['start']*2000,row['end']*2000
        track[a:b] = master[a:b]
    audio = np.concatenate([track[a*2000:b*2000] for a,b in info['spans']])
    if assets == name:
        with wave.open(str(inputs/(assets+'.wav')),'wb') as wav:
            wav.setparams((2,2,48000,len(audio),'NONE',''))
            wav.writeframes(audio.repeat(2).tobytes())
    api,ui = [json.loads((root.parent/'act2-motion'/('Raise'+ext)).read_text(encoding='utf8'))
              for ext in ('.api.json','.json')]
    # Allow motion past the first frame, especially on the driver's gesture.
    if not info.get('last'):
        del api['59'], api['4']['inputs']['lock_last_frame']
        ui['nodes'] = [n for n in ui['nodes'] if n['id']!=59]
        ui['links'] = [l for l in ui['links'] if l[0]!=50]
    nodes = {n['id']:n for n in ui['nodes']}
    if not info.get('last'):
        nodes[4]['inputs'][-1]['link'] = None
    def edit(i,key,value,index=0):
        api[str(i)]['inputs'][key] = value
        node=nodes[i]
        node['widgets_values'][index]=value
        if key in node.get('widgets_values_named',{}):
            node['widgets_values_named'][key]=value
    if info.get('last'):
        edit(59,'image',info['last'])
    edit(3,'image',assets+'.png')
    edit(2,'value',info['prompt'])
    edit(58,'audio',assets+'.wav')
    edit(60,'file',assets+'.mp4')
    edit(19,'value',round(frames/24,3))
    for i in (10,15):
        edit(i,'seed',info['seed'],1)
    for i in (17,26,30,31):
        edit(i,'filename_prefix',api[str(i)]['inputs']['filename_prefix'].replace(
            'Motion/Raise','Act3/'+name))
    for node in ui['nodes']+ui['groups']:
        if 'title' in node:
            node['title']=node['title'].replace('Raise',name)
    ui['id']=str(uuid.uuid5(uuid.NAMESPACE_URL,'RainPool/Act3/'+name))
    nodes[23]['widgets_values'][0]=f'第三幕 · {name} · Blender {frames} 帧动作参考，首帧和分角色原声。'
    for data,ext in [(api,'.api.json'),(ui,'.json')]:
        (root/(name+ext)).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(name,frames,len(audio)/48000)
