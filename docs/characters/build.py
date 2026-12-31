"""从原位置编制离线索引。只写索引，绝不移动、改名或修改素材。"""
import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
from collections import Counter
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
AI = 'Gemini-chan Universe/'
CHAR = AI + 'assets/characters/'
EP = AI + 'episodes/'
NAI = 'docs/naiwa/references/'
GENERAL = NAI + 'general/'
# 即使历史导出或独立工程中仍有副本，也不再收录已淘汰的两种旧三视图。
RETIRED_SHEETS = {
    'ae236fa1c9aea5283d9d03392fffcb46e1b4d99cca096c7171bbd3d6fe037bd8',
    '97665fc675b39938adc0e299c3740a281079279f2c08c21ee1a29b2838d88319',
}
EPIC = 'naiwa-epic/assets/'
PIG = '.agents/skills/pig-generator/references/base/pig-base.md'
CREDIT = CHAR + 'SOURCES_AND_CREDITS.md'
DOUBLE = 'characters/_notes/dual-README.md'
ROOT_CHAR = 'characters/'
BIBLE = AI + 'docs/bible/visual-voice-cards.md'
LORE = 'docs/naiwa/README.md'
SPEC = 'naiwa-epic/SPEC.md'
ORIGINAL = '原版'
CORE, EXTRA, SCENE, REF, TEST, UNKNOWN = '设定', '衍生', '镜头', '资料', '试稿', '待整理'
ROLES = {
    'gemini': ('Gemini 娘', '哈基米 猫娘 哈Gemi', '猫耳、紫蓝渐变长发、异色瞳。星夹与金眼同侧，连续镜头的眼色请对照侧脸特写。'),
    'deepseek': ('DeepSeek 娘', '大肥鱼 蓝色大肥鱼 鲸鱼娘', '蓝白女仆装、鲸鳍耳和鲸尾。冬装有铁盆手提、头顶两种状态。'),
    'claude': ('Claude 娘', '克劳姬 克劳德 圣女', '橙色长发、花饰与纹章书。留意原版和 Q 版披肩、腰封的差异。'),
    'chatgpt': ('ChatGPT 娘', '白龙娘 GPT娘', '银白长发、龙角与龙尾。原版的服装和道具细节收在整张设定板上。'),
    'doubao': ('豆包娘', '豆包 邻家萌妹', '官方头像与黑衣社区造型。与紫发 Seedance 娘分开建档。'),
    'seedance': ('Seedance 娘', 'Seed 娘 豆包Seed', '紫蓝渐变侧马尾、SEED 工牌、录音笔与手绘平板，随身带豆包小玩偶。'),
    'glm': ('GLM 娘', 'Z.AI 智谱娘', '乌黑长直发配幽蓝挑染、Z 字蝴蝶结与黑皮厚书，学院派优等生。'),
    'grok': ('Grok 娘', 'xAI 小魔王', '金发双马尾、小王冠与黑金双刃 X 战斧，张扬中二小魔王。'),
    'kimi': ('Kimi 娘', '月之暗面', '银白渐蓝长发、五线谱星月裙、三棱镜彩虹与长笛，空灵文艺气质。'),
    'minimax': ('MiniMax 娘', '海螺 海螺娘', '珊瑚橙短发、场记板包、毛绒录音笔与海螺，元气制作人。'),
    'qwen': ('Qwen 娘', '通义千问 千问娘', '蓝紫侧麻花辫、中式贝雷帽、蓝白折扇与绣花手袋，清雅国风。'),
    'naiwa': ('奶蛙', '奶娃 奶总 乃琳 龙蛙 Milk Frog', '单张角色参考用通用设定图，多图按需补充手、足、眼、嘴。视频首帧用实际场景画面。'),
    'naidan': ('奶蛋', 'NaiDan', '蛋形轮廓。另收录社区贴纸和相关作品封面。'),
    'naishu': ('奶鼠', 'NaiShu', '圆耳鼠形。立绘、贴纸中的同一文件已合并显示。'),
    'naidou': ('奶豆', 'NaiDou', '圆润豆形。注意与黑色短发的「豆奶」区分。'),
    'dounai': ('豆奶', 'DouNai', '人形、深色短发。与「奶豆」分开索引。'),
    'naigou': ('奶狗', 'NaiGou', '垂耳、四足，张嘴大笑的犬形家族成员。'),
    'pig': ('小猪', 'Pig 猪猪', '四足、黑色豆豆眼、粉色猪鼻与卷尾。基准图为二维手绘。'),
    'lulu': ('噜噜', '水豚噜噜 Capylulu', '短梗橘子、橙色短裤。四种表情为委屈、开心、惊讶和偷笑。'),
    'lumei': ('噜妹', '水豚噜妹 小噜妹', '粉色荷叶边睡帽、双叶橘子配白环、灯笼短裤式连体睡衣。'),
    'thanos': ('灭霸', 'Thanos 紫薯精 灭建国 扎啤', '蓝紫色光头、宽厚竖纹方下巴。基准造型含终局金黑战甲、蓝白高中校服与天鹅湖白裙，另有衍生二创造型。'),
}
AI_IDS = ['gemini', 'deepseek', 'claude', 'chatgpt', 'doubao', 'seedance', 'glm', 'grok', 'kimi', 'minimax', 'qwen']
FAMILY = ['naiwa', 'naidan', 'naishu', 'naidou', 'dounai', 'naigou']
with (HERE / 'stickers.tsv').open(encoding='utf8') as f:
    STICKERS = {r['file']: (r['character'], r['title']) for r in csv.DictReader(f, delimiter='\t')}
COVERS = {}
family_page = ROOT / 'naiwa-epic/compositions/scene-nai-family.html'
if family_page.exists():
    for key, title in re.findall(r'bv: "([^"]+)", work: "([^"]+)"', family_page.read_text(encoding='utf8')):
        COVERS.setdefault(key, title)


def item(who, version, kind, title, source, doc, scope=CORE):
    cast = who if isinstance(who, dict) else dict.fromkeys(who.split(), version)
    return dict(cast=cast, kind=kind, title=title, source=source, doc=doc, scope=scope)


def ai_art(p):
    name = p.stem
    folder, version = p.parts[-3:-1]
    if p.as_posix() == CHAR + 'gemini/outfits/naiwa/奶蛙-Gemini星裙.png':
        return item('naiwa', 'Gemini 星裙版', '立绘', '奶蛙穿 Gemini 星裙 · 正面',
                    'Gemini 娘服饰 · AI 生成', (p.parent / 'README.md').as_posix(), EXTRA)
    if p.parent.as_posix() == CHAR + 'gemini/outfits/naiwa/捧腹大笑':
        return item('naiwa', 'Gemini 星裙版', '贴纸', '捧腹大笑 · ' + name,
                    'Gemini 娘服饰 · AI 生成', (p.parent / 'README.md').as_posix(), EXTRA)
    series = {'duos-01': '双人互动', 'groups-01': '群像互动', 'groups-02': '群像互动第二辑',
              'park-teen-01': '游乐园大乱斗', 'park-teen-02': '游乐园漫游记'}
    if p.parent.parent.parent.as_posix() == CHAR + 'gemini/stickers' and p.parent.parent.name in series:
        manifest = p.parent.parent / '清单.json'
        entry = next(row for row in json.loads(manifest.read_text(encoding='utf8'))
                     if row['name'] == p.relative_to(p.parent.parent).as_posix())
        who = ' '.join(ref.split('/characters/')[-1].split('/')[0] for ref in entry['refs'])
        version = '少女版' if p.parent.parent.name.startswith('park-teen-') else 'Q版'
        return item(who, version, '贴纸', p.parent.name[3:] + ' · ' + name[3:],
                    series[p.parent.parent.name] + ' · AI 生成', (p.parent.parent / '预览.html').as_posix(), EXTRA)
    if p.parent.as_posix() == CHAR + 'gemini/stickers/daily-01/输出':
        return item('gemini', 'Q版', '贴纸', name.replace('-', ' · ', 1),
                    '今天也很忙 · AI 生成', (p.parent.parent / 'README.md').as_posix(), EXTRA)
    seasons = CHAR + 'gemini/stories/seasons-01/'
    if p.as_posix() == seasons + '输入/动作/302A-坐姿参考.png':
        return item('gemini chatgpt', 'Q版', '场景参考', '前辈的下午茶 · 列车坐姿底图',
                    '四季小剧场 · 动作参考', seasons + 'README.md', REF)
    dayoff = CHAR + 'gemini/stories/dayoff-01/'
    jobs = CHAR + 'gemini/stories/jobs-01/'
    story = p.as_posix().startswith(seasons + '输出/')
    outing = p.as_posix().startswith(dayoff + '输出/')
    working = p.as_posix().startswith(jobs + '输出/')
    if story or outing or working or p.parent.as_posix() == CHAR + 'gemini/stickers/swap-01/输出':
        code, partner, title = name.split('-', 2)
        other = 'chatgpt' if partner == 'GPT' else partner.lower()
        cast = 'gemini ' + other if other in AI_IDS else 'gemini'
        if working:
            return item(cast, 'Q版', '二创', f'{code} · Gemini × {partner} · {title}',
                        '试工第一天 · AI 生成', jobs + 'README.md', EXTRA)
        if outing:
            return item(cast, 'Q版', '二创', f'{code} · Gemini × {partner} · {title}',
                        '今天不上班 · AI 生成', dayoff + 'README.md', EXTRA)
        if story:
            return item(cast, 'Q版', '二创', f'{code} · Gemini × {partner} · {title}',
                        f'四季小剧场 · {version}', seasons + 'README.md', EXTRA)
        return item(cast, 'Q版', '贴纸', f'{code} · Gemini × {partner} · {title}',
                    '双向换装 · AI 生成', (p.parent.parent / 'README.md').as_posix(), EXTRA)
    closet = CHAR + 'gemini/stickers/closet-01/'
    if p.as_posix().startswith(closet):
        doc = closet + 'README.md'
        if version in ('输出', '备选'):
            return item('gemini', 'Q版', '贴纸', name.replace('-', ' · '),
                        '换装间 · ' + ('主选' if version == '输出' else version), doc, EXTRA)
        if version == 'Claude比例修订':
            return item('claude', 'Q版', '立绘', '橙花与纹章书 · 正面', '比例修订 · AI 生成', doc, EXTRA)
        if version == '服装':
            if name == 'claude':
                return item('claude', 'Q版', '立绘', '换装前的服装参考', '用户参考图', doc, REF)
            return item('reference', ORIGINAL if name == 'minimax' else 'Q版', '服装',
                        name + ' · 换装参考', 'ZipZipPipe · ai-girls', doc, REF)
    if '/双版素材/' in p.as_posix():
        who = folder.removesuffix('娘').lower()
        match = re.fullmatch(r'([A-E]\d+)_([^_]+)_(.+)', name)
        if match and who in AI_IDS and version in ('原版', 'Q版'):
            code, kind, title = match.groups()
            gen = version == 'Q版' or code.startswith('E')
            kind = {'道具': '局部细节', '元素': '局部细节', '服装': '服装', '侧脸': '侧脸',
                    '三视图': '三视图', '表情': '表情'}.get(kind, kind)
            return item(who, version, kind, title, 'AI 补画' if gen else '设定板拆分', DOUBLE)
        return
    who = folder
    if who not in AI_IDS:
        return
    if version == 'turnarounds':
        spec = {'sheet-overview': ('设定板', '完整人设 · 服装与局部细节'),
                'expressions-02': ('表情', '八种表情 · 合集'),
                'turnaround-01': ('三视图', '正面 / 侧面 / 背面')}
        if name in spec:
            return item(who, 'Seed 版' if who == 'doubao' else ORIGINAL, *spec[name],
                        'lmy414 · 社区设定', CREDIT)
    if version == 'base':
        if name.startswith('adult-'):
            return item(who, ORIGINAL, '立绘', '全身立绘', 'ZipZipPipe · Pixiv', CREDIT)
        if name.startswith('chibi-'):
            return item(who, 'Q版', '立绘', 'Q 版原始截帧', 'ZipZipPipe · 视频截帧', CREDIT)
        if name.startswith('turnaround-') and 'aigengtu' in name:
            q = 'chibi' in name
            return item(who, 'Q版' if q else ORIGINAL, '三视图', '两头身蓝裙' if q else '长裙女仆',
                        'aigengtu · 作者待核', CREDIT)
        if name == 'official-doubao-avatar':
            return item(who, '官方头像', '头像', '官方头像', '豆包 · 非开放许可', CREDIT)
        if name.startswith('generated-doubao-'):
            sheet = 'turnaround' in name
            return item(who, '黑衣版', '三视图' if sheet else '立绘', '黑衣 · ' + ('正侧背' if sheet else '全身'),
                        '社区生成', CREDIT)
    if version == 'outfits' and name.startswith('ep01-winter-'):
        title = '反光马甲 · 司机' if 'driver' in name else ('乘客 · 铁盆头顶' if 'head' in name else '乘客 · 手提铁盆')
        return item(who, '冬装', '服装', title, 'EP01 · 冬日省电版', EP + 'ep01/storyboard.md')


def episode(p):
    part = p.relative_to(EP).parts
    name = p.stem
    if part[0] == 'jiqi-cat':
        doc = EP + 'jiqi-cat/README.md'
        if part[1] == '输出' and re.fullmatch(r'\d{2}-.+', name):
            number, title = name.split('-', 1)
            guests = {'10': ' deepseek chatgpt', '11': ' claude',
                      '14': ' deepseek chatgpt claude', '35': ' deepseek'}
            return item('gemini' + guests.get(number, ''), 'Q版', '贴纸', number + ' · ' + title,
                        '极其猫的随波逐流 · AI 生成', doc, EXTRA)
        if part[1] == '输入' and name.startswith('chibi_'):
            return item('claude', 'Q版', '贴纸', name, 'Claude大小姐的日记本 · 画风参考', doc, REF)
        if name == 'Gemini-脸型':
            return item('gemini', 'Q版', '局部细节', '脸型与表情 · 用户参考', '极其猫的随波逐流', doc, REF)
    if part[:2] == ('ep01', 'keyframes'):
        shot = name[:3]
        titles = dict(S01='上车', S02='车内对话', S03='后排捂鼻', S04='颠簸', S05='急刹',
                      S06='司机回头', S07='下车')
        if shot in titles:
            cast = {'S03': 'deepseek', 'S05': 'deepseek', 'S06': 'gemini'}.get(shot, 'gemini deepseek')
            return item(cast, '冬装', '关键帧', titles[shot] + ' · ' + name,
                        'EP01 · 冬日省电版', EP + 'ep01/storyboard.md', SCENE)
    if part[:2] == ('ep02', 'keyframes'):
        titles = {'S01_start': '股神附体', 'S02A_chibi': '拉袖口', 'S03C_breakout': '红柱破顶',
                  'S05A_chibi': '还有白饭吃吗', 'S22_freeze': '定格'}
        if name in titles:
            cast = {'gemini': '交易室造型'}
            if name.endswith('chibi'):
                cast['deepseek'] = 'Q版'
            return item(cast, None, '关键帧', titles[name] + ' · ' + name,
                        'EP02 · 交易室', EP + 'ep02/keyframes/ep02-chibi.md', SCENE)
    if part[:3] == ('rain-pool', 'act1', 'input') and name in ('RP-Rain', 'RP-Driver'):
        driver = name == 'RP-Driver'
        return item('gemini' if driver else 'deepseek', '雨夜版', '关键帧',
                    '雨夜 · 反光马甲司机' if driver else '雨夜 · 后排乘客',
                    '明明不顺路 · 第一幕', EP + 'rain-pool/act1/README.md', SCENE)
    if (len(part) == 4 and part[0] == 'rain-pool' and re.fullmatch(r'act\d+', part[1])
            and part[2] == 'input' and name in ('Driver', 'Passenger')):
        driver = name == 'Driver'
        return item('gemini' if driver else 'deepseek', '雨夜版', '关键帧',
                    '雨夜 · 司机正面' if driver else '雨夜 · 乘客托腮',
                    '明明不顺路 · 第' + part[1][3:] + '幕', EP + 'rain-pool/README.md', SCENE)
    if part[:3] == ('rain-pool', 'work', 'tela') and name in ('driver', 'driver2', 'mirror', 'orig'):
        return item('gemini', '雨夜版' if name != 'orig' else ORIGINAL,
                    '局部细节' if name == 'mirror' else '立绘',
                    {'driver': '反光马甲 · 全身', 'driver2': '反光马甲 · 半身',
                     'mirror': '后视镜 · 异色瞳', 'orig': '原设参考'}[name],
                    '明明不顺路 · 工作图', EP + 'rain-pool/act1/README.md', TEST)


LAUGH = {'bent': '弯腰', 'handshead': '双手抱头', 'hands-on-head': '双手抱头', 'headback': '仰头',
         'head-back': '仰头', 'lying': '躺地', 'lying-down': '躺地', 'squint': '眯眼',
         'belly': '捧腹', 'holding-belly': '捧腹'}


def laugh(p, original):
    key = re.sub(r'^(naiwa-|laugh-)?(face-|laugh-)?', '', p.stem)
    if key in LAUGH:
        return item('naiwa', '经典版', '表情' if 'face' in p.stem else '动作',
                    LAUGH[key] + '大笑' + (' · 面部特写' if 'face' in p.stem else ' · 全身'),
                    '原视频 · 白底参考' if original else '纪录片 · 透明图层',
                    p.with_suffix('.md').as_posix() if original else SPEC, REF if original else CORE)


def epic(p):
    path, name = p.as_posix(), p.stem
    if '/sprites/' in path:
        key = name.removeprefix('sprite-')
        actions = {'beach': '海滩', 'console': '游戏机', 'crawl': '爬行', 'dance': '跳舞', 'fist': '握拳',
                   'laugh-belly-hd': '捧腹大笑 · 高清', 'laugh-belly': '捧腹大笑', 'laugh-hands': '抱头大笑',
                   'laugh-jump': '跳跃大笑', 'laugh-lieflat': '躺地大笑', 'laugh-pixel': '像素大笑',
                   'look': '张望', 'pixel-think': '像素思考', 'shy': '害羞', 'smug': '得意'}
        return item('naiwa', '像素版' if 'pixel' in name else '动画版', '精灵图',
                    actions.get(key, key), '纪录片 · 动作序列', SPEC, EXTRA)
    if '/stickers/' in path:
        if p.name in STICKERS:
            who, title = STICKERS[p.name]
            return item(who, '像素版' if '像素' in title else '社区版', '贴纸', title,
                        '纪录片 · 社区贴纸', SPEC, EXTRA)
        return
    if '/covers/' in path:
        bv = name.split('_')[0]
        title = COVERS.get(bv, bv)
        roles = [i for i in FAMILY if ROLES[i][0] in title or (i == 'naiwa' and '奶蛙' in title)]
        # 封面按作品主题索引，不把角色名当作独立立绘的证据。
        return item(' '.join(roles or ['reference']), '作品封面', '封面', title, '纪录片 · ' + bv, SPEC, REF)
    if '/paintings/' in path:
        paintings = dict(cafe_salon='咖啡馆', chirico_mystery='街角之谜', creation_0645='创造奶蛙',
                         fallen_angel='堕落天使', great_wave_0351='神奈川冲浪里', las_meninas='宫娥',
                         last_supper_0357='最后的晚餐', madonna_icon='圣母像', medusa_raft='梅杜萨之筏',
                         napoleon_0380='拿破仑', renoir_umbrellas='雨伞', ruins_temple='神殿废墟',
                         school_of_naiwa_0692='奶蛙学院', scream_0353='呐喊', socrates_death='苏格拉底之死',
                         starry_night_0354='星夜', vermeer_milkmaid='倒牛奶的女仆', water_lilies_0350='睡莲')
        return item('naiwa', '名画版', '名画', paintings.get(name, name), '纪录片 · 名画二创', SPEC, EXTRA)
    if '/fanart/' in path or name.startswith('meme-'):
        return item('naiwa', '社区版', '二创', {'meme-rain-window': '雨窗', 'meme-creation-of-naiwa': '创造奶蛙',
                    'meme-fear-mother': '母亲'}.get(name, COVERS.get(name, name)), '纪录片 · 二创', SPEC, EXTRA)
    if name.startswith('campus_') or name == 'naiwa_textbook_cover':
        title = dict(campus_dorm_guard='宿舍', campus_hnust_standee='校园立牌',
                     campus_military_standee='军训立牌', naiwa_textbook_cover='奶蛙学封面')
        return item('naiwa', '校园版', '实物', title.get(name, name), '纪录片 · 校园', SPEC, REF)
    if name == 'kf_naishu_pool':
        return item('naishu', '历史资料', '档案', '许愿池截图', '纪录片 · 史料', SPEC, REF)
    if '/keyframes/' in path:
        return item('reference', '历史资料', '档案', name, '纪录片 · 史料', SPEC, REF)
    who = name.removeprefix('naiwa-')
    if who in FAMILY or who == 'front':
        return item('naiwa' if who == 'front' else who, '经典版', '立绘', '正面立绘', '纪录片 · 家族立绘', SPEC)
    return laugh(p, False)


def mj_art(p):
    path, name = p.as_posix(), p.stem
    if path.startswith('MJ-Universe/characters/灭霸/'):
        base = 'MJ-Universe/characters/灭霸/'
        doc = base + 'README.md'
        sub = p.parent.name
        if sub == '设定图':
            ver = '终局铠甲' if '终局铠甲' in name else ('蓝白校服' if '校服' in name else ('天鹅湖白裙' if ('天鹅湖' in name or '芭蕾' in name) else '经典重甲'))
            return item('thanos', ver, '设定板', name, 'MJ 宇宙 · 角色设定图', doc, CORE)
        if sub == '厨师':
            return item('thanos', '碎花围裙', '二创', '厨师 · ' + name, 'MJ 宇宙 · 碎花围裙厨师', base + '厨师/README.md', EXTRA)
        return item('thanos', '通用版', '资料', name, 'MJ 宇宙 · 灭霸', doc, REF)
    if path.startswith('MJ-Universe/episodes/灭霸-'):
        sub = p.parent.name
        ep_doc = f'MJ-Universe/episodes/{sub}/README.md'
        if sub == '灭霸-ASMR':
            ver = '终局铠甲' if '终局铠甲' in name else ('经典金甲' if '经典金甲' in name else '居家/校服')
            return item('thanos', ver, '关键帧', 'ASMR · ' + name, 'MJ 宇宙 · 深夜 ASMR', ep_doc, EXTRA)
        if sub == '灭霸-广播体操':
            return item('thanos', '蓝白校服', '关键帧', '广播体操 · ' + name, 'MJ 宇宙 · 广播体操', ep_doc, EXTRA)
        if sub == '灭霸-芭蕾舞':
            ver = '天鹅湖白裙' if 'GrandJete' in name else '终局铠甲·芭蕾'
            return item('thanos', ver, '关键帧', '芭蕾舞 · ' + name, 'MJ 宇宙 · 艺术馆芭蕾', ep_doc, EXTRA)
        if sub == '灭霸-四小天鹅':
            if name.startswith('参考-'):
                return item('reference', 'BV1au4y1F77d', '资料', '四小天鹅 · ' + name, 'B站参考 BV1au4y1F77d', ep_doc, REF)
            return item('thanos', '天鹅湖白裙', '关键帧', '四小天鹅 · ' + name, 'MJ 宇宙 · 四小天鹅', ep_doc, EXTRA)
    return None


def root_char_art(p):
    name = p.stem
    parts = p.relative_to(ROOT_CHAR).parts
    if len(parts) < 3:
        return
    who, ver_en = parts[0], parts[1]
    if who not in AI_IDS or ver_en not in ('original', 'chibi'):
        return
    version = ORIGINAL if ver_en == 'original' else 'Q版'
    match = re.fullmatch(r'([A-E]\d+)_([^_]+)_(.+)', name)
    if match:
        code, kind, title = match.groups()
        gen = ver_en == 'chibi' or code.startswith('E')
        kind = {'道具': '局部细节', '元素': '局部细节', '服装': '服装', '侧脸': '侧脸',
                '三视图': '三视图', '表情': '表情'}.get(kind, kind)
        return item(who, version, kind, title, 'AI 补画' if gen else '设定板拆分', DOUBLE)
    spec = {'sheet-overview': ('设定板', '完整人设 · 服装与局部细节'),
            'expressions-02': ('表情', '八种表情 · 合集'),
            'turnaround-01': ('三视图', '正面 / 侧面 / 背面')}
    if name.endswith('-ref'):
        return item(who, version, '立绘', '社区参考图', 'ZipZipPipe · ai-girls', 'characters/' + who + '/README.md')
    if name in spec:
        return item(who, 'Seed 版' if who == 'seedance' else ORIGINAL, *spec[name],
                    'lmy414 · 社区设定', CREDIT)
    if name.startswith('adult-'):
        return item(who, ORIGINAL, '立绘', '全身立绘', 'ZipZipPipe · Pixiv', CREDIT)
    if name.startswith('chibi-'):
        return item(who, 'Q版', '立绘', 'Q 版原始截帧', 'ZipZipPipe · 视频截帧', CREDIT)
    if name.startswith('turnaround-') and 'aigengtu' in name:
        q = 'chibi' in name
        return item(who, 'Q版' if q else ORIGINAL, '三视图', '两头身蓝裙' if q else '长裙女仆',
                    'aigengtu · 作者待核', CREDIT)
    if name == 'official-doubao-avatar':
        return item(who, '官方头像', '头像', '官方头像', '豆包 · 非开放许可', CREDIT)
    if name.startswith('generated-doubao-'):
        sheet = 'turnaround' in name
        return item(who, '黑衣版', '三视图' if sheet else '立绘', '黑衣 · ' + ('正侧背' if sheet else '全身'),
                    '社区生成', CREDIT)


def classify(p):
    path, name = p.as_posix(), p.stem
    if path.startswith('MJ-Universe/'):
        return mj_art(p)
    if path.startswith(ROOT_CHAR):
        return root_char_art(p)
    if path.startswith(CHAR):
        return ai_art(p)
    if path.startswith(EP):
        return episode(p)
    if path.startswith(EPIC):
        return epic(p)
    if path == PIG.replace('.md', '.png'):
        return item('pig', '手绘版', '立绘', '四足小猪 · 基准图', '技能参考', PIG)
    if path == GENERAL + '奶蛙通用设定图.png':
        return item('naiwa', '通用版', '设定板', '通用设定图 · 单图首选', '三视图 · 表情 · 捧腹大笑 · 手足', GENERAL + 'README.md')
    if path.startswith(GENERAL + '细节/'):
        details = {'手部': '四指与捧腹', '足部': '三趾与站姿', '眼睛': '视线与开合', '嘴巴': '嘴型与大笑'}
        if name in details:
            return item('naiwa', '通用版', '局部细节', name + ' · ' + details[name], '通用设定 · 高清细节', GENERAL + 'README.md')
    if path.startswith(NAI + 'expressions/'):
        return laugh(p, True)
    if path.startswith('.agents/skills/gif-transparent-background/assets/examples/'):
        return item('naiwa', '动画版', '动图', ('原始' if name == 'original' else '透明') + '动图 · ' +
                    p.suffix[1:].upper(), '透明动图示例', '.agents/skills/gif-transparent-background/SKILL.md', EXTRA)
    if path == 'naiwa-pixel-mv/public/naiwa-front.png':
        return item('naiwa', '经典版', '立绘', '正面 · 像素 MV 输入', '像素 MV', 'naiwa-pixel-mv/README.md')
    if path in ('naiwa_mario_concept.png', 'naiwa_mario_pixel_preview.png'):
        title = '马里奥像素概念图' if 'concept' in name else '马里奥像素精灵表预览'
        return item('naiwa', '像素版', '二创', title, 'motion_kit · 像素动画', 'motion_kit/README.md', EXTRA)
    if path.startswith('docs/exports/gemini-share-test/assets/'):
        names = {'01_model_01': '南瓜屠夫', '02_model_01': '万圣节南瓜', '03_model_01': '万圣节面具',
                 '06_model_02': '楼梯倒爬', '10_model_01': '电视爬出', '10_model_02': '破门',
                 '10_model_03': '双人走廊', '10_model_04': '下水道气球', '10_model_05': '骑车',
                 '10_model_06': '三角头', '10_model_07': '浴帘剪影', '11_model_02': '爬出电视'}
        doc = 'docs/exports/gemini-share-test/万圣节血夜屠夫奶娃角色生成.md'
        key = name.removeprefix('turn_')
        if key in names:
            return item('naiwa', '万圣节版', '二创', names[key], '历史对话 · 生成图', doc, EXTRA)
        return item('reference', '恐怖片参考', '场景参考', name, '历史对话 · 外部参考', doc, REF)


def excluded(p):
    path = p.as_posix()
    if path.startswith(EP + 'rain-pool/work/') and (
        p.parent.name in ('frames', 'glass', 'clay', 'depth', 'qc', 'input') or p.stem.isnumeric()
    ):
        return '预演帧'
    if path.startswith('naiwa-epic/.hyperframes/') or (p.parts[0].startswith('%E5%') and p.parts[1] == 'out'):
        return '成片抽帧'
    if path.startswith(EP) and (p.name in ('check.jpg', 'timeline.jpg', 'S07_compare.jpg', 'S07_576_AB.jpg')
                                or p.name in ('scene-car-winter.png', 'scene-trading-room.png', 'office-bg.jpg')):
        return '空景与对比图'
    if path.startswith(EPIC + 'images/avatars/') or path.startswith(EPIC + 'images/gangshou-avatar'):
        return '作者头像'
    if path.startswith('docs/exports/chatgpt-share-6ae69d79/images/') or p.name.startswith('chroma-fixture'):
        return '电脑照片与色块'


def scan():
    skip = {'.git', 'node_modules', '.venv', 'venv', '__pycache__', '.cache'}
    suffixes = {'.jpg', '.jpeg', '.png', '.webp', '.gif', '.avif', '.bmp'}
    for parent, dirs, files in os.walk(ROOT):
        dirs[:] = sorted(d for d in dirs if d not in skip)
        if Path(parent).is_relative_to(ROOT / EP / 'rain-pool/work'):
            dirs[:] = [d for d in dirs if d != 'temp']
        for name in sorted(files):
            p = (Path(parent) / name).relative_to(ROOT)
            if p.suffix.lower() in suffixes:
                yield p


def compile_catalog():
    tracked = set(subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0'))
    ignored, shared, local = Counter(), [], []
    overrides = json.loads((HERE / 'overrides.json').read_text(encoding='utf8'))
    for p in scan():
        path = p.as_posix()
        row = overrides.get(path)
        if not row and (reason := excluded(p)):
            ignored[reason] += 1
            continue
        if not row:
            row = classify(p)
        with (ROOT / p).open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
            stream.seek(0)
            with Image.open(stream) as im:
                w, h = im.size
                alpha = 'A' in im.getbands() or 'transparency' in im.info
                im.verify()
        if digest in RETIRED_SHEETS:
            ignored['已停用三视图'] += 1
            continue
        if not row and path.startswith('%E5%') and '/references/expressions/' in path:
            # 独立 MV 工程的旧参考副本只在内容完全相同时沿用来源说明。
            original = Path(NAI + 'expressions') / p.name
            if (ROOT / original).is_file() and hashlib.sha256((ROOT / original).read_bytes()).hexdigest() == digest:
                row = classify(original)
        if not row:
            row = item('pending', UNKNOWN, UNKNOWN, p.stem, '需确认角色', '', UNKNOWN)
            print('待整理', path)
        if not row['cast'] or set(row['cast']) - set(ROLES) - {'reference', 'pending'}:
            raise ValueError('未知角色 ' + path)
        if row['doc'] and not (ROOT / row['doc']).is_file():
            raise ValueError('说明链接失效 ' + row['doc'])
        group = shared if path in tracked and row['scope'] != UNKNOWN else local
        group.append(dict(path=path, **row, hash=digest, w=w, h=h, alpha=alpha))
    return shared, local, ignored


def serialize(key, rows):
    def encode(data):
        return json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    meta = ''
    if key == 'catalog':
        meta = 'const roles = ' + encode(ROLES) + '\n'
        meta += 'const links = ' + encode(dict(ai=BIBLE, aiGirls='characters/ai-girls.md', credits=CREDIT, double=DOUBLE, lore=LORE, general=GENERAL + "README.md", pig=PIG, thanos='MJ-Universe/characters/灭霸/README.md')) + '\n'
    return meta + 'const ' + key + ' = [\n' + ''.join(encode(r) + ',\n' for r in rows) + ']\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='检查索引是否与磁盘一致，不写入')
    args = parser.parse_args()
    shared, local, ignored = compile_catalog()
    rows = shared + local
    print('工作区', len(rows) + sum(ignored.values()), '入册路径', len(rows), '去重后', len({r['hash'] for r in rows}))
    print('按用途排除', dict(ignored))
    for key, records in [('catalog', shared), ('local', local)]:
        print(key, len(records), dict(Counter(r['scope'] for r in records)))
        out = HERE / (key + '.js')
        data = serialize(key, records)
        if args.check:
            if not out.exists() and key == 'local' and not records:
                continue
            if not out.exists() or out.read_text(encoding='utf8') != data:
                raise SystemExit(out.name + ' 需要刷新')
        else:
            out.write_text(data, encoding='utf8', newline='\n')
