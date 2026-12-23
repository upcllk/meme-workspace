"""Construct replayable Tela H3 workflows, based on the previous act's two shots."""
from pathlib import Path
import json
import subprocess as sp
import shutil
import uuid

root = Path(__file__).resolve().parent
old = root.parent / 'act2'
inputs = root / 'input'
common = ("A single continuous shot. Follow the hand trajectory, timing and head turns of <Video 1> only. "
          "Render the adult passenger, room, proportions and detailed 2D anime art exactly as <Picture 1>, "
          "same blue eyes, navy hair and maid uniform, rain and passing night lights, locked camera. "
          "Her anatomical right hand stays on screen left. Left hand remains out of view. ")
shots = {
    'Raise': ('Passenger', 896341, common +
        "Her EMPTY right palm leaves her cheek as she sits up. She glances down and reaches all the way DOWN out of the bottom of frame into her lap by 0.58 s. "
        "Only then does the top edge of a phone enter from the BOTTOM edge at 0.8 s. "
        "She lifts the black phone from her lap with that same hand in one smooth rising arc, turning her wrist to show the map to the driver and extending her elbow forward. "
        "By 1.45 s she presents the upright phone beside her face on screen left, pale map with forked blue and red routes, slight settling and steady hold. "
        "Annoyed eyebrows, synchronized Mandarin dialogue from 0.87 s. No cuts, writing or subtitles."),
    'Lower': ('Reply', 896342, common +
        "Silent reaction. For the first 0.45 s she freezes mid-glare, holding the phone at eye level. Her expression falls, shoulders sink. "
        "She tilts the phone away from the viewer and lowers it with her right hand in a smooth unbroken downward arc. "
        "By 1.16 s the phone and hand both disappear completely below the bottom edge. She leaves the phone in her lap. "
        "Her eyes lead a slow head turn towards the window on screen left. Only the EMPTY right hand returns from below. "
        "Her cheek settles into the palm by 1.9 s, hair follows, she breathes out, looking at the rain, lips closed throughout. No cut, no dialogue, no captions.")
}
for name, (base, seed, prompt) in shots.items():
    api, ui = [json.loads((old / (base + ext)).read_text(encoding='utf8'))
               for ext in ('.api.json', '.json')]
    nodes = {n['id']: n for n in ui['nodes']}
    for key in ('3', '59'):
        image = api[key]['inputs']['image']
        shutil.copyfile(old / 'input' / image, inputs / image)
    sp.run(['ffmpeg','-v','error','-y','-i',str(old / 'input' / (base + '.wav')),
            '-af', 'atrim=end_sample=112000' if name == 'Raise' else
            'atrim=start_sample=114000:end_sample=226000,asetpts=PTS-STARTPTS',
            str(inputs / (name + '.wav'))], check=True)
    def set_value(i, field, value, slot=0):
        api[str(i)]['inputs'][field] = value
        n = nodes[i]
        n['widgets_values'][slot] = value
        if field in n.get('widgets_values_named', {}):
            n['widgets_values_named'][field] = value
    set_value(2, 'value', prompt)
    set_value(58, 'audio', name + '.wav')
    set_value(19, 'value', 2.333)
    for i in (10,15):
        set_value(i,'seed',seed,1)
    for i in (17,26,30,31):
        set_value(i,'filename_prefix',api[str(i)]['inputs']['filename_prefix'].replace(
            'Act2/' + base, 'Motion/' + name))
    api['60'] = dict(class_type='LoadVideo',inputs=dict(file=name+'.mp4'))
    api['4']['inputs']['reference_video'] = ['60',0]
    ui['id'] = str(uuid.uuid5(uuid.NAMESPACE_URL, 'RainPool/Motion/' + name))
    ui['last_node_id'], ui['last_link_id'] = 60, 51
    ui['nodes'].append(dict(id=60,type='LoadVideo',pos=[395,530],size=[330,320],
        flags={},order=2,mode=0,title='Blender • ' + name,
        inputs=[dict(name='file',type='COMBO',widget=dict(name='file'),link=None)],
        outputs=[dict(name='VIDEO',type='VIDEO',links=[51])],
        properties={'Node name for S&R':'LoadVideo'},widgets_values=[name+'.mp4'],
        widgets_values_named=dict(file=name+'.mp4')))
    assert nodes[4]['inputs'][3]['name']=='reference_video'
    nodes[4]['inputs'][3]['link']=51
    ui['links'].append([51,60,0,4,3,'VIDEO'])
    nodes[23]['widgets_values'][0]='Blender 56 帧动作参考 · '+name+' · 原画首尾帧与独立音频。'
    for n in ui['nodes']+ui['groups']:
        if 'title' in n:
            n['title']=n['title'].replace(base,name)
    for obj, ext in ((api,'.api.json'),(ui,'.json')):
        (root/(name+ext)).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
