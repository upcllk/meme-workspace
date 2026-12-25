# 角色档案

在本地浏览器打开 [index.html](index.html)。页面直接读取原文件，保留目录结构即可离线使用。只复制 HTML 会丢失索引、样式和图片。

## 找图与选图

- 从角色卡进入，按用途、版本和类型筛选。从「全部素材」搜索可跨角色查找。按 `/` 聚焦搜索框，空格分隔的关键词要同时满足。试试 `大肥鱼 Q版 侧脸`、`Gemini 冬装`、`奶蛙 捧腹`。
- 点击素材看大图。用左右方向键翻页，按 Esc 关闭。点击画面切换原尺寸，透明图可切换底色。五位 AI 娘的设定板可跳到三视图、表情、服装和局部细节区域，放大后可滚动查看全宽。
- 点加号跨角色选图，选中 2 至 4 份可并排对照。打开「已选」再导出，就能获得所选素材的 CSV。其他页面导出的是全部筛选结果，包含还没翻到的项目。
- 预览中可填写可检索的备注。已选和备注按文件内容保存在当前浏览器。换浏览器、移动页面、清理网站数据或换掉原图后可能不可见。重要备注请随清单导出。
- 预览中可打开原图、复制相对路径或查看来源说明。路径以工作区根目录为起点。清单含原始尺寸、来源、备注、重复文件位置和 SHA-256，不含图片本身。

## 收录范围

[五位 AI 娘的 Q 版人设图](../../Gemini-chan%20Universe/assets/characters/Q版人设图/README.md)收录正侧背三视图、四种表情、服装和局部细节。Gemini 另有新版正面立绘，豆包采用黑衣版。

| 系列 | 角色与资料 | 归类方式 |
| --- | --- | --- |
| AI 娘 | [人设与配音](../../Gemini-chan%20Universe/docs/bible/visual-voice-cards.md)、[来源与许可](../../Gemini-chan%20Universe/assets/characters/SOURCES_AND_CREDITS.md)、[双版说明](../../Gemini-chan%20Universe/assets/characters/双版素材/README.md) | Gemini、DeepSeek、Claude 标明设定板拆分图和 AI 补画。ChatGPT 的局部见整板。豆包官方头像、黑衣版和 Seed 版分开。 |
| 单集 | [EP01](../../Gemini-chan%20Universe/episodes/ep01/storyboard.md)、[EP02](../../Gemini-chan%20Universe/episodes/ep02/keyframes/ep02-chibi.md)、[明明不顺路](../../Gemini-chan%20Universe/episodes/rain-pool/README.md) | 同框图按出镜角色关联，EP02 的 Q 版大肥鱼与正比 Gemini 各记自己的造型。 |
| 奶蛙家族 | [知识库](../naiwa/README.md)、[通用设定与提示词](../naiwa/references/general/README.md)、[纪录片说明](../../naiwa-epic/SPEC.md) | [通用版](index.html#naiwa?version=通用版)含一张设定总图和手、足、眼、嘴四张细节图。单参考位用总图。笑脸和动作优先用透明版，白底原帧归入「资料」。 |
| 小猪 | [基准图说明](../../.agents/skills/pig-generator/references/base/pig-base.md) | 现有四足手绘基准图。 |

「设定」用于查找造型基准。「衍生」包括二创、动图、精灵图和社区贴纸。「镜头」保留单集画面。「试稿」包括本机生成测试。「资料」收录作品封面、历史截图和外部参考。未能确认独立身份的人物只随资料或试稿收录。封面按作品标题关联，社区贴纸名称为检索描述，部分家族成员按外观推定。授权、署名和推定细节请核对原说明。

图册按 SHA-256 合并相同文件，保留全部来源路径。不同裁切、尺寸和格式分别计数。多人同框、同图多用途会产生交叉，角色卡上的数量不可直接相加。透明通道标记来自文件格式，不保证背景完全透明。

扫描工作区内的 PNG、JPEG、GIF、WebP、AVIF、BMP，包括隐藏技能目录、本机工作图和独立项目中的图像。跳过依赖与缓存、连续预演帧、成片抽帧、作者头像、空景、对比拼图和电脑照片等。音视频与工程文件沿用原项目入口，压缩包内副本不重复展开。

## 更新索引

浏览现成图册无需安装依赖。重建需要 Git、Python 3.11 或更新版本和 Pillow。在工作区根目录执行以下命令，然后刷新图册。

```powershell
python -X utf8 docs/characters/build.py
```

[build.py](build.py) 只更新两份索引。已在根仓库跟踪且已归类的素材进入 [catalog.js](catalog.js)。本机未跟踪、被忽略、独立项目和待整理图片进入 Git 忽略的 `local.js`。新克隆仅有仓库索引，刷新后会补入本机内容。

- 常规新增沿用现有目录与命名。没有匹配规则的图片会在命令输出和图册「待整理」中列出。
- 修正单张归属可编辑 [overrides.json](overrides.json)。键为工作区相对路径，角色 ID 见脚本的 `ROLES`。下面的示例使用已有文件，缺少说明时可把 `doc` 设为空字符串。
- 贴纸名称在 [stickers.tsv](stickers.tsv) 中维护。新增角色时同步更新脚本里的角色表和 [页面](library.js) 的分组与封面规则。不要手改生成的索引。

```json
{
  ".agents/skills/pig-generator/references/base/pig-base.png": {
    "cast": {"pig": "手绘版"},
    "scope": "设定",
    "kind": "立绘",
    "title": "四足小猪 · 基准图",
    "source": "技能参考",
    "doc": ".agents/skills/pig-generator/references/base/pig-base.md"
  }
}
```

用以下命令校验原图、说明路径及索引一致性。新图片加入 Git 暂存后需重新生成索引，才能从本机层转入共享层。

```powershell
python -X utf8 docs/characters/build.py --check
```
