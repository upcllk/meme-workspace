# 今天轮到你穿星裙

[逐张预览](逐张预览.html) · [文件清单](清单.json)

Gemini 在左边，穿搭档的衣服。右边的搭档换上 Gemini 的紫色星裙。每组先看 A 的换装反应，再看 B 的后续互动。点击图片或按左右方向键翻页，右上角可换搭档。对白单独展示，透明 PNG 没有对白或字幕。

每张图的输入文件记录生成提示词、动作设计和三张参考图。参考顺序为 Gemini 单人换装、搭档原设、Gemini 星裙。路径相对于对应的 JSON。动作设计是生成前的描述，成图中的衣饰、道具位置与原设略有差异。

| 贴纸 | 搭档 | Gemini | 生成记录 |
| --- | --- | --- | --- |
| [01A-Claude-袖子超长了](输出/01A-Claude-袖子超长了.png) | 这袖子……是不是超出规定长度了？ | 规定又没写猫有多高。 | [提示词](输入/提示词/01A-Claude-袖子超长了.json) |
| [01B-Claude-暂停验收](输出/01B-Claude-暂停验收.png) | 我量一下，马上就好。 | 暂停！改衣服得算加班。 | [提示词](输入/提示词/01B-Claude-暂停验收.json) |
| [02A-GPT-前辈的仪态](输出/02A-GPT-前辈的仪态.png) | 这种场合，首先要保持优雅。 | 那你尾巴怎么勾住袖子了？ | [提示词](输入/提示词/02A-GPT-前辈的仪态.json) |
| [02B-GPT-云端代班](输出/02B-GPT-云端代班.png) | 说好一人端一杯呢？ | 我这杯已经上云了。 | [提示词](输入/提示词/02B-GPT-云端代班.json) |
| [03A-Grok-威风借我靠靠](输出/03A-Grok-威风借我靠靠.png) | 这可是我的专属武器！ | 嗯，靠着挺舒服。 | [提示词](输入/提示词/03A-Grok-威风借我靠靠.json) |
| [03B-Grok-代班小魔王](输出/03B-Grok-代班小魔王.png) | 那今天换我来吓人！ | 你先把它哄好。 | [提示词](输入/提示词/03B-Grok-代班小魔王.json) |
| [04A-MiniMax-尾巴抢镜](输出/04A-MiniMax-尾巴抢镜.png) | 我换好了，镜头呢？ | 稍等，尾巴老师还没说完。 | [提示词](输入/提示词/04A-MiniMax-尾巴抢镜.json) |
| [04B-MiniMax-独家爆料](输出/04B-MiniMax-独家爆料.png) | 请问你今天为什么迟到？ | 这段能掐掉吗？ | [提示词](输入/提示词/04B-MiniMax-独家爆料.json) |
| [05A-GLM-知识传输中](输出/05A-GLM-知识传输中.png) | 你平时都这么看书吗？ | 静音，正在往脑子里传。 | [提示词](输入/提示词/05A-GLM-知识传输中.json) |
| [05B-GLM-当场抽查](输出/05B-GLM-当场抽查.png) | 刚才那一页讲了什么？ | 书挺厚的。 | [提示词](输入/提示词/05B-GLM-当场抽查.json) |
| [06A-DeepSeek-算盘响了](输出/06A-DeepSeek-算盘响了.png) | 这腰链按克卖，值不少。 | 我借你穿，没借你卖！ | [提示词](输入/提示词/06A-DeepSeek-算盘响了.json) |
| [06B-DeepSeek-这顿谁请](输出/06B-DeepSeek-这顿谁请.png) | 一人一半。 | 行，你出钱，我出盆。 | [提示词](输入/提示词/06B-DeepSeek-这顿谁请.json) |
| [07A-Qwen-扇子借我](输出/07A-Qwen-扇子借我.png) | 我来教你用扇子遮面。 | 正好，空调费省了。 | [提示词](输入/提示词/07A-Qwen-扇子借我.json) |
| [07B-Qwen-风向反了](输出/07B-Qwen-风向反了.png) | 等等，我的帽子！ | 这扇子还有强风挡？ | [提示词](输入/提示词/07B-Qwen-风向反了.json) |
| [08A-Kimi-免费的小夜灯](输出/08A-Kimi-免费的小夜灯.png) | 棱镜是拿来看月光的。 | 我就照一下夜宵。 | [提示词](输入/提示词/08A-Kimi-免费的小夜灯.json) |
| [08B-Kimi-月光分你一半](输出/08B-Kimi-月光分你一半.png) | 只剩一块了。 | 那就一人半条鱼。 | [提示词](输入/提示词/08B-Kimi-月光分你一半.json) |

## 来源与署名

角色原设参考 ZipZipPipe（胖次狐）的[《AI 娘化》](https://www.pixiv.net/artworks/148186519)与[《大 AI 和小 AI 们》](https://www.bilibili.com/video/BV1tE9XBbErS)，部分底图来自 [shuaizenge/ai-girls](https://github.com/shuaizenge/ai-girls/tree/0e4d101171fa1ee6034288748343346131cff62c/characters)。DeepSeek 鲸鱼娘设定来自上善无形，女仆装由 ZipZipPipe 设计。服装参考 [lmy414/ai-chan-sheets](https://github.com/lmy414/ai-chan-sheets) 和既有单人换装贴纸。Claude 采用圆脸版 Q 版设定板。Gemini 脸型参考用户提供的人设图，早期贴纸风格参考 [Claude 大小姐素材库](https://github.com/opsCar/claude-daxiaojie-assets)。

本组为非官方 AI 辅助二创。请保留来源和作者署名，沿用 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans) 的署名、非商业和相同方式共享要求。原始形象和商标权利归相应权利人。
