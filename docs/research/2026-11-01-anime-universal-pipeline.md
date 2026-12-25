# 二次元动漫高质量通用工作流与角色迁移管线指南

## 背景与痛点根因

在将写实或非同比例人物的服饰、发型与动作迁移到动漫/卡通角色（如奶娃）时，通用多模态或写实模型（如 FLUX、通用 Qwen Edit）常产生以下违和现象：
1. **解剖骨骼拓扑强行锁定**：写实先验导致模型在迁移百褶裙与抹胸时，强行继承了参考女孩的沙漏型细腰、平坦马甲线与修长人类大腿，造成“大头萌物 + 人类骨盆与细腿”的硬拼撕裂。
2. **缺乏二次元平涂与形变容忍度**：通用模型追求写实皮肤肌肉光影，缺乏二次元动漫中“浑圆下垂无腰大肚子也能自然穿戴百褶裙”的 2D 赛璐珞先验。

---

## 本机已部署二次元全套模型资产

依据本机 RTX 4070 Ti (12GB 显存) 与 E 盘存储规范，全套二次元工业级模型已通过国内镜像直连完成部署：

| 模型分类 | 模型文件名 | 存储物理子目录 | 核心职责 |
| :--- | :--- | :--- | :--- |
| **动漫顶级底模** | `animagine-xl-3.1.safetensors` | `models/checkpoints/` | 纯血日系赛璐珞画风，数十万动漫标签库，彻底摆脱真人骨骼与发脏阴影 |
| **动漫线稿 ControlNet** | `mistoLine_fp16.safetensors` | `models/controlnet/` | 锁定动漫服饰边缘、发丝结构，防止跨身形迁移时衣服变形 |
| **动漫姿态 ControlNet** | `OpenPoseXL2.safetensors` | `models/controlnet/` | 提取并压缩人物肢体动作骨骼，适配 Q 版与矮胖萌物体态 |

---

## 两大核心场景的通用工作流解法

### 场景一：跨身形服饰迁移（以奶娃穿人类百褶裙为例）

1. **三步解耦重绘链路**：
   - **Step 1（先验切断）**：将抹胸下沿（`y >= 645`）整块腹部、细腰与腿部彻底涂白清空，建立平滑羽化遮罩（Mask）。切忌“只擦大腿”，必须将勒在细腰上的百褶裙与人类腹肌一并纳入重绘。
   - **Step 2（二次元底模重构）**：利用 `animagine-xl-3.1` 或 Qwen 双参考图，将百褶裙拓扑重构为“宽松包裹在浑圆黄色大肚腩下方自然垂坠”。
   - **Step 3（足部收口）**：下摆延伸短粗小腿与深色独立小脚爪，双脚落地站稳，画布底端预留纯净空白。

### 场景二：动漫 IP 角色多姿态 / 场景 / 表情批量生产

1. **工作流标准链路（ComfyUI Multi-Pass）**：
   `Input Prompt/LoRA -> OpenPose/LineArt ControlNet -> Animagine XL 3.1 -> FreeU_V2 -> KSampler (DPM++ 2M SDE, 28步) -> Detailer Pass -> Tile Upscale`
2. **提示词规范模版**：
   - **Positive Prompt**：
     `masterpiece, best quality, very aesthetic, anime coloring, [角色核心设定, 如: yellow round body, big green circular eyes, dark pupils, smooth face, no nose], [服装与动作, 如: bomber jacket, sunglasses, angel wings, adjusting sunglasses, pleated skirt], white background, clean lines`
   - **Negative Prompt**：
     `lowres, bad anatomy, bad hands, text, error, missing fingers, extra digit, fewer digits, cropped, worst quality, low quality, normal quality, jpeg artifacts, signature, watermark, username, blurry, human skin, realistic, photographic`
3. **推荐采样参数**：
   - 采样器：`dpmpp_2m_sde_gpu` 或 `euler_ancestral`
   - 调度器：`karras`
   - 步数：`28 ~ 32` 步
   - CFG Scale：`6.5 ~ 7.0`
