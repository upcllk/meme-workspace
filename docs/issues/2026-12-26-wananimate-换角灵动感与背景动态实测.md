# 2026-12-26 WanAnimate 换角灵动感、身材锁定与背景动态实测

## 1. 现象与触发条件
将横屏日系独舞短视频（`1024×576`，30 fps，`20.41s`，7 个硬切镜头）的主角替换为灭霸（保留原片 4 套日系服装），在本机 12GB 显存（RTX 4070 Ti）上依次对比了：
- Tela H3 `Ref2VA` + 黑底白线 Canny 轮廓（强模糊 v1 与锐利轮廓 v2）；
- `WanAnimate2ToVideo`（`wan_animate_2_distill_int8_convrot`，10 步 LCM，`CFG=1.0`，30 fps）；
- `WanAnimateToVideo` v1（`Wan2_2-Animate-14B_fp8_scaled_e4m3fn_KJ_v2`）+ `SAM2` + `SDPose` 全身骨骼（含未挂 LoRA 与挂 `lightx2v` + `relight` 双 LoRA 的 5 组掩码对照）。

排查出的核心问题包括：
1. Tela H3 强模糊轮廓版动作僵硬，缺少歪头、拧腰、弹手腕等灵动微动作；
2. `WanAnimate2` 首轮误用“只换头”的倾身参考图，导致身体仍是原女孩纤细身材；
3. `WanAnimate2` 在 `reference_image_strength=1.15–1.20` 下背景车辆、行人、看板与海浪几乎静止；
4. 纯背影参考图在转身回正面时出现胸前露腹肌（镜 5）或正面猜脸偏差（镜 6）；
5. `WanAnimateToVideo` v1 在 `background_video` 模式下会硬拷贝掩码内像素（未挖空漏回原女孩、灰洞留灰边、黑洞留黑边、OpenCV 虚化补洞盖住灭霸下半身），且未挂蒸馏 LoRA 时单镜 97 帧耗时 `22.8 分钟`。

## 2. 影响范围
适用于本机 ComfyUI 下使用 `MiniMax-H3`、`WanAnimate2`、`Wan2.2-Animate` 进行**单人舞蹈动作迁移与实景换角**的工作流选型与参数配置。相关成片记录见 [灭霸-日系lalaland](../../MJ-Universe/episodes/灭霸-日系lalaland/README.md)。

## 3. 证据链条
- **镜 1 灵动感与真身控制变量对照**（统一使用同一张紫色肌肉真身首帧 `首帧-01-舞会香槟纱裙灭霸.png`）：
  - `H3 v1`（双边滤波 + 高斯模糊 Canny，`864×480`，24 fps，`81.1s`）：轮廓断碎，手腕与头颈微动作偏僵。
  - `H3 v2`（去双边模糊锐利 Canny + 敏捷提示词，`864×480`，24 fps，`87.4s`）：恢复部分耷拉手腕与指点律动，速度最快。
  - `WanAnimate2`（`reference_image_strength=1.15`，原片 RGB 30 fps 驱动，`832×480`，`264.2s`）：100% 保留宽肩粗臂紫手与肌肉身材，且 1:1 复刻歪头、拧腰、耷拉手腕、食指轻点、快门拖影与 30 fps 顺滑度，零头发/浅肤色泄露。
- **镜 2 背景动态与掩码对照**（`97` 帧，`832×480`，30 fps）：
  - `WanAnimate2`（`ref_str=1.15`）：`342.9s`，人物满分，背景基本钉死在静止首帧。
  - `WanAnimate2`（`ref_str=0.85` + 动态运镜/车流提示词）：`339.3s`，**零遮罩边，白面包车驶出左侧画面**，右侧行人动态仍较弱。
  - 后期模拟推进（`scale 1.0 → 1.12` + 微幅横移）：`~1s`，仅缩放画面，车与行人未真实位移。
  - `WanAnimateToVideo` v1 + `SAM2` + `SDPose`（无 LoRA，`CFG=5.0`, 16 步，未挖空）：`1152.7s`，背景真实运动，但漏回黑发女孩且高光过曝。
  - `WanAnimateToVideo` v1 + `SAM2` 挖空灰洞 `+36px`（无 LoRA，`CFG=3.0`, 20 步）：`1367.8s`，灭霸出现且背景真实运动，但外缘保留平涂灰边。
  - `WanAnimateToVideo` v1 挂双 LoRA（`lightx2v_I2V_14B_480p_cfg_step_distill_rank64_bf16` + `WanAnimate_relight_lora_fp16`，6 步 `CFG=1.0`）：单镜降至 **`223.6s–233.5s`（提速 `6.1×`）**；但 `rawbg` 漏回女孩、`InvertMask` 锁死灰洞、`128` 灰洞与 `0` 黑洞均保留平涂边、`OpenCV Telea` 虚化补洞（`288.9s`）直接盖住灭霸下半身。
- **纯背影参考穿帮**：镜 5 用 `首帧-05`（纯背影）转身时敞开开衫露腹肌；镜 6 用 `首帧-06`（纯背影）转身正面猜脸偏差。改用同造型带清晰正脸的 `首帧-02` / `首帧-03` 后一次修复。
- **ComfyUI 源码核对**：`comfy_extras/nodes_wan.py` 显示 `WanAnimate2ToVideo` 无 `background_video`/`character_mask` 槽位，`CONTINUE_MOTION_FRAMES = 1`；`comfy/model_base.py:1706` 对 `concat_mask` 执行 `mask = 1.0 - mask`（验证 `InvertMask` 会把灰洞锁死，不反转才是正向极性）。

## 4. 根因分析
1. **灵动感差异**：强模糊 Canny 会抹断头颈、手腕与手指线条，而 `WanAnimate2` 直接编码原片 RGB 运动分支，保留三维朝向、微表情与动态模糊。
2. **背景静止根因**：`WanAnimate2ToVideo` 机制上以静态 `reference_image` 为唯一场景底图；`reference_image_strength > 1.0` 会把静止背景钉得更死。
3. **v1 遮罩残留根因**：本机 `WanAnimateToVideo` v1 + `Wan2_2-Animate-14B_fp8_scaled_e4m3fn_KJ_v2` 在 `background_video` 模式下会将掩码内输入像素硬带入画布（无论原女孩、灰、黑或虚化补洞均会残留/覆盖），并非单纯通过改变填充色或 `GrowMask` 尺寸就能消除。
4. **v1 耗时根因**：未挂载 4/6 步蒸馏 LoRA 时需执行 `CFG=3.0–5.0 × 16–20 步`（32–40 次前向），挂载 `lightx2v` + `relight` 后降至 6 次前向。

## 5. 解决与规避措施
1. **本机首选方案**：采用 **`WanAnimate2ToVideo`（`wan_animate_2_distill_int8_convrot`，10 步 LCM，`CFG=1.0`，`WanAnimate2Cache cpu/int8`）**：
   - 需要最强身份/身材锁定且接受静态背景时用 `reference_image_strength=1.15`；
   - 需要兼顾背景车辆/视差动态且零遮罩边时用 `reference_image_strength=0.85` 并在 `positive` / `positive_pose` 中明确写出运镜与背景运动。
2. **长镜头防爆显存**：超过 `81` 帧的镜头按 `4k+1` 网格拆段，使用 `continue_motion` 传入上一段最后 1 帧并剔除接缝重复的第 0 帧（`reference_image` 全程固定原干净首帧）。
3. **背影起势镜头禁用纯背影作 `reference_image`**：改用同服装、带清晰正脸的参考图驱动，避免转正时自由发挥服装或脸部。
4. **实景换人避坑**：不再在本机依赖 `WanAnimateToVideo` v1 单步 `background_video` 做无边实景换人；如需“原片动态背景 + 无遮罩角色”，优先走 **“WanAnimate2 抠出角色前景 + 专业视频去人底板后期合成”** 或云端视频换人模型。
5. **模型下载与校验**：`WanAnimate_relight_lora_fp16.safetensors` 与 `lightx2v_I2V_14B_480p_cfg_step_distill_rank64_bf16.safetensors` 优先通过 ModelScope 国内直连下载并校验 SHA256。

### 附：本机三档换角/视频模型选型速查（`RTX 4070 Ti 12 GB`）

| 需求 | 选用模型 | 实测速度（`480p` 单镜） | 核心特征 |
| :--- | :--- | :--- | :--- |
| 创作新场景、多人群舞、快出预览 | **`MiniMax-H3 Ref2VA`**（Tela） | **`~1.3 分钟`** | 泛化强、最快，适合大开大合同步动作；细碎微动作略逊 |
| 单人灵动独舞、微表情、不在意远处行人严格复刻 | **`WanAnimate2`**（`ref_str=0.85`） | **`~5 分钟`** | 30 fps 灵动度极强、零遮罩边；车/浪/视差能动，行人弱于原片 |
| 电影级实景换人（车流/行人/运镜/调色 1:1 保留） | **`MoCha 14B`**（`WanVideoWrapper`） | **`~5.3 分钟`**（`sageattn`, 4 步） / `~15 分钟`（`sdpa`, 6 步） | 端到端拼入原视频 latent + 单首帧 mask，零遮罩边、光影最佳 |

## 6. 验证结果与未决事项
- 已在本机实测并留存完整对照：镜 1 四版并排对照（`H3 v1 / H3 v2 / WanAnimate2` 真身同图）、镜 2 背景动态三法对照与双 LoRA 五组掩码对照。
- 遗留事项：`WanAnimate2` `ref_str=0.85` 全片 7 镜重跑版（`26m17s`，复用镜 2）已完成逐镜验收：0% 飞发回漏，镜 1 宾客/散景、镜 2 面包车、镜 3/6 巷道与红灯笼视差、镜 7 海浪拍岸均显著活起来；仅镜 6 在 `0.85` 强度下出现开衫卫衣敞开露出紫色胸肌的喜剧变化。
- **后续突破 · `MoCha 14B`（2026-12-26 晚）**：通过 ModelScope 纯直连下载 `Wan2_1_mocha-14B-preview_fp8_e4m3fn_scaled_KJ.safetensors`（`13.36 GB`，SHA256 `91229c28083ba123...`）与 `lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors`（`601 MB`，SHA256 `37d49218544b9e0b...`），安装 `ComfyUI-WanVideoWrapper` 并用 `WanVideoTextEmbedBridge` 复用现有 `umt5_xxl_fp8_e4m3fn_scaled`（需设 `merge_loras=False`，`ref2` 填充至与 `ref1` 同尺寸 `832×480`）。镜 2（81 帧，`BlockSwap=40`，`6 步 CFG=1.0`，单首帧 mask）实测耗时 `903.7s`（`15m04s`），**100% 保留原片动态背景（车流、右侧行人真实走动、推镜视差），零纯色遮罩边、零飞发泄露，人物光影与灵动感全面胜出**。
