# MJ 宇宙（MJ Universe）

归档 **MJ 宇宙** 相关角色设定图、参考素材、音频与短视频分镜资产。

## 参考 Wiki 与梗库

- **MJ Universe Wiki**：https://github.com/merlinyan05/mj-universe-wiki
- **在线百科**：https://www.snakegame.com.cn/mj-universe/

## 角色目录（冷归档）

| 角色 | 说明 |
| :--- | :--- |
| [灭霸](characters/灭霸/README.md) | 终局铠甲、蓝白校服与天鹅湖白裙设定图，梗库备忘与固定音色卡 |

## 节目与单集（`episodes/`）

| 目录 | 说明 |
| :--- | :--- |
| [灭霸-ASMR](episodes/灭霸-ASMR/README.md) | 深夜助眠 ASMR 节目素材、配音与成片记录 |
| [灭霸-广播体操](episodes/灭霸-广播体操/README.md) | 蓝白校服操场广播体操关键帧与预览说明 |
| [灭霸-芭蕾舞](episodes/灭霸-芭蕾舞/README.md) | 艺术馆舞台芭蕾关键帧与成片记录 |
| [灭霸-四小天鹅](episodes/灭霸-四小天鹅/README.md) | 参考 `BV1au4y1F77d` 的四灭霸舞蹈首帧与成片记录 |

## 归档规范（冷归档）

- **角色主目录只做冷归档**：`characters/<角色>/README.md` 仅保留稳定角色资产——基准设定图清单（`设定图/`）、角色梗库与人物关系、固定音色 ID 及入口索引；**不写入节目/视频成片参数、剪辑版本、音视频时长、抽帧验收或早期留档**。
- 节目与视频资产统一放在 `episodes/<角色>-<节目>/` 并在各自 `README.md` 中记录制作元数据；静态单主题二创图可放在 `characters/<角色>/<主题>/`（元数据下沉至该子目录 `README.md`）。图片直接提交 Git，大体积视频由根 `.gitignore` 忽略；终版成片上传 Google Drive 后，校验大小与 MD5 并把文件 ID 与链接回写至对应节目 `README.md`。
- 新增角色或调整设定图/节目目录后，同步更新本目录索引并按 [角色档案说明](../docs/characters/README.md) 重建校验索引。
