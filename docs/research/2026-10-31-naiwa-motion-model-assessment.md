# 奶娃舞蹈：专用动作迁移与角色替换模型评估

评估日期：2026-10-31。状态：资料与本机接口核查完成，所有新模型效果、耗时和显存均待实测。

## 决策结论

对“奶娃女仆按原舞步跳舞，之后制作池塘与趴地奶娃青蛙”的目标，建议先试 **Wan-Animate-2 Distilled 官方 INT8 + 原生节点 + CPU动作缓存**。它直接接收角色图和原动作视频，可避开本素材已观察到的人体骨架漏检；本机已有全部执行节点，不必先安装节点或升级服务。主模型超过12GB，需要部分卸载到系统内存；这是首选验证路线，不是已验证可流畅运行的保证。

若需求硬性限定为“原海滩背景继续保留，只替换中央舞者”，则选择 **Wan2.2 Animate（第一代）的 Mix 模式**，优先Q3_K_M量化试验；SCAIL-2是支持同类替换的第二候选，暂不优先投入其更大的模型和遮罩调试成本。

“视频里提话”在本次任务中按“视频里替换”理解。声音不处理。此次没有下载模型、安装节点、重启、提交任务、释放模型缓存、修改其他工作流或运行任何GPU推理。

## 两种模式不能混为一谈

| 目标 | 实际条件 | 适合路线 | 奶娃与鲸鱼的影响 |
| --- | --- | --- | --- |
| 保留原视频背景，替换舞者 | 原片背景、目标区域遮罩、角色图、动作条件；遮挡处仍需生成补全 | Wan2.2 Animate Mix；SCAIL-2 replacement | 主角遮罩外的鲸鱼通常继续存在。改成趴地青蛙需要第二个区域/角色处理或单独合成 |
| 保留动作，重新生成角色及背景 | 身份参考与动作参考；背景由参考/提示和模型生成 | Wan-Animate-2；Wan2.2 Animate Move；SCAIL-2 animation；VACE姿态控制 | 可以重设场景，但不能保证一个参考图同时精确控制舞者与青蛙。先单主角、后配角合成较易验收 |

替换模式的“保留背景”是生成模型的目标，不等于原视频背景像素完全不变。需要像素级保留时，要把原背景与生成区域做最终遮罩合成，并处理原人物移除后露出的区域。

主角为黄色、无头发、连续梨形头身、绿色圆眼、简洁小弧形闭嘴、奶油色肚皮、黑白女仆装。人形舞者向此类身体比例迁移具有明显形态差异；模型演示和论文不构成本角色一定成功的证据。

## 本机只读核查

核查来源：运行中服务的GET `/object_info`、文件目录、模型safetensors头部、安装包自带模板。环境为Windows 11、RTX4070Ti 12GB、约48GB RAM；安装源码版本文件为v0.43.0。

| 项目 | 现场结果 | 复用结论 |
| --- | --- | --- |
| `WanAnimateToVideo` | 原生执行节点存在，实验性节点 | 第一代Animate可接入，但没有专用主模型 |
| `WanAnimate2ToVideo` / `WanAnimate2Cache` | 原生节点存在，实验性节点 | Animate 2不需要先安装WanVideoWrapper |
| `WanSCAILToVideo` / `SCAIL2ColoredMask` | 原生节点存在 | SCAIL-2条件与彩色遮罩节点可复用 |
| `SAM3_Detect` / `SAM3_VideoTrack` | 原生节点存在，无对应权重 | 可作为新分割路线，不能说已可直接运行 |
| `SDPoseKeypointExtractor` / `SDPoseDrawKeypoints` / `SDPoseFaceBBoxes` | 已加载 | 可复用第一代Animate的身体姿态；适配效果需验证 |
| GGUF包 | `comfyui-gguf-reboot` 26.08.05；有普通、Advanced、DynamicVRAM加载节点 | VACE已运行不代表Animate 2架构识别正确 |
| KJNodes | 1.5.3 | 工具节点可复用；新模板仍需逐类检查 |
| VLM包 | 磁盘存在；现场没有`VLMSAM2VideoSegmentation`执行节点 | 不能凭安装目录与模型文件宣称SAM2流程可用 |
| SAM2 | `.pt`与Transformers版safetensors各一份，见下表 | 均不等同于Kijai SAM2 loader所需格式 |
| `UNETLoader` | 当前主模型选项为空 | 无原生safetensors Animate/SCAIL主模型可复用 |

本机自带 `video_wan_animate2.json`、`video_wan_animate2_distilled.json`、`video_wan21_scail2_character_replacement.json`、`video_wan21_scail2_character_replacement_int8.json`。遍历子图后，与运行中接口比对，两个Animate 2模板与SCAIL INT8模板的执行节点类均存在；`MarkdownNote`是前端说明节点，不是缺失的后端执行节点。此检查不包含权重加载、完整输入校验与推理兼容性。

第一代官方模板名为 `video_wan2_2_14B_animate.json`，本机模板包中未找到，已在线读取官方JSON。它包含DWPose与Kijai SAM2；文档只列KJNodes和controlnet_aux并不完整，应以JSON实际节点为准。

现有ComfyUI仓库有三个未跟踪下载/备份目录，评估未改动。工作区开始时干净。本机其他MiniMax权重不属于这些模型家族，不能替代Wan文本编码器、CLIP Vision或VAE。

## 方案能力与依赖

### A. Wan-Animate-2：本次建议先验证的动作迁移路线

官方于2026-08-07发布Base和Distillation权重。它用原视频的内部参考分支驱动动作，不需要外部DWPose、ViTPose、SDPose、人脸裁剪或SAM分割。节点名仍为`pose_video`，此处应输入原始动作视频帧，不能因为名称沿用而误接黑底骨架。VACE直接RGB导致外观混入的历史结论不能机械套用到这一专用架构。

- 必须：Animate 2主模型、UMT5、Wan2.1 VAE、身份图与驱动视频；采用官方模板时保留CLIP Vision身份和驱动参考编码。
- 官方INT8蒸馏主模型：独立10步模板，无需额外LightX2V LoRA。不要把Base模板的6步LightX2V配置直接套过来。
- 可选：`WanAnimate2Cache`，以RAM换时间；本机应设`cpu`，先用`int8`缓存。模板部分节点默认`gpu/int8`，不适合直接照搬到12GB。
- 不需要：角色LoRA、换脸模型、音频模型、外部姿态与遮罩预处理模型。
- 当前原生输入没有第一代的`background_video`、`character_mask`，不能把它当成保留原背景的Mix替换器。
- 论文展示的Lite实时、多角色、视角控制能力，不等于此本地权重/节点已支持全部功能；不承诺4070Ti实时。

量化注意：社区Animate 2 GGUF的模型卡专门说明，普通GGUF loader可能丢失用于选择`animate2`架构的元数据，静默识别成普通Wan I2V。必须使用支持显式`model_type=animate2`的加载器，例如 `Rebels_w3a8_Loader` 的“GGUF Unet Loader + model_type (Rebels)”，并确认日志为`WAN_Animate2`。本机未安装该包，也未证明当前GGUF fork可正确识别，不能将“已有GGUF节点”视为满足依赖。新增节点将需要依赖审查及重启；本次未执行。

### B. Wan2.2 Animate：真正的Mix/Move双模式

- 必须：Animate专用主模型、UMT5、Wan2.1 VAE、身份参考；官方图另接CLIP Vision、身体pose与脸部条件。
- Mix额外必须：目标区域遮罩和背景视频；可由SAM2、SAM3或其他已经验收的逐帧mask提供。分割功能必需，不限定非得是某个品牌分割模型。
- Move：去掉`background_video`与`character_mask`，重新生成场景；仍需外部动作提取。原官方流程会提取身体与人脸，不能称为内部无需预处理。
- 身体可先复用现有SDPose与修正后的主体检测框；首33帧的结果不能外推到359帧。SDPose骨架与训练控制分布的匹配尚待实测。
- 奶娃需要闭嘴，原动漫脸部表情驱动可能反而不合目标；先不接`face_video`做身体驱动，再对照脸部控制。它在节点schema中可选；省略后的质量未验证。
- 标准官方模板额外节点包：`comfyui_controlnet_aux`、`ComfyUI-segment-anything-2`；KJNodes已装。前者依赖包含ONNX Runtime GPU、OpenCV、SciPy等；安装后需要重启。不能在本次评估中隐式自动安装。
- 更贴合本机的改图路线：原生SDPose + 原生SAM3替换模板的DWPose/SAM2前处理，保留`WanAnimateToVideo`。无需新节点包，但需要SAM3权重和接线验收；不是原封不动的官方模板。
- LightX2V加速LoRA可选；普通步数基线不依赖它。relight LoRA可选，仅解决融合方向，不保证身份或动作。

官方预处理脚本另一套选择是`yolov10m.onnx` + ViTPose-H + SAM2，并可选pose retarget。FLUX.1-Kontext仅在增强姿态重定向时使用，不是上传角色图的必需模型；不要为此次起步额外下载FLUX。

### C. SCAIL-2：支持替换的端到端候选

原生官方模板支持replacement与animation，原视频RGB可直接驱动，无需强制人体骨架。但**身份图遮罩和驱动视频彩色语义遮罩仍然重要**，端到端不能解释成无分割。其遮罩用颜色绑定角色，黑色/白色还控制背景可见性。

- 必须：SCAIL-2主模型、UMT5、Wan2.1 VAE、官方模板中的CLIP Vision，以及正确的参考/驱动mask。
- 官方自动模板用 `sam3.1_multiplex_fp16.safetensors` + 核心SAM3节点生成mask；手工或已有分割结果可以替代自动分割模型，但不能省掉语义遮罩构造。
- 可选：DPO LoRA改善细节；relight LoRA改善替换融合；LightX2V为快速模式需要，普通40步基线可不用。没有额外强制的人脸识别或换脸模型。
- 本机模板的执行节点均已存在，故采用原生流程无需WanVideoWrapper或另装社区SCAIL包。仍缺主模型、视觉编码器和SAM3权重。
- 官方支持端到端512p/704p，其他尺寸要求H/W均可被32整除。建议480×704作为低负载实验；704×1024属于原生704档，“720输出”需后处理，不能冒称原生720。

相较A，本任务要多调遮罩且下载更大；跨物种与多对象能力是候选价值，但不等于该奶娃形态、趴地青蛙和12GB已验证。NVFP4/MXFP8混合权重虽更小，不能按文件大小认定4070Ti可高效执行，不推荐作为本机起步精度。

### D. 现有VACE：零新增下载的对照基线

可复用VACE Q3、UMT5 FP8、Wan VAE、SDPose，不需要新增主模型。它是通用可控视频编辑模型；已知身体骨架加独立奶娃图比整段原RGB更符合身份目标，但首帧模糊、露齿笑、动作精度问题仍在。480×704、33帧、28步约563秒来自已读取记录，不是本次重新测速，也不能证明Animate一定更快或更好。

## 精确文件与下载清单

大小采用**十进制字节/GB**，避免把模板中实际按GiB显示的“GB”与下载站十进制GB相混。下列精确字节来自本机目录或2026-10-31直连ModelScope文件元数据GET，未请求权重文件内容。总量不包含节点源代码、Python wheels、临时缓存和视频输出；未选精度不用全部下载。

### 共享组件

| 文件 | 单文件字节 | 放置类别 | 必须性/现有情况 |
| --- | ---: | --- | --- |
| `umt5_xxl_fp8_e4m3fn_scaled.safetensors` | 6,735,906,897 | `models/text_encoders/` | 四条路线共用；本机已有同名同大小，未在本次重算全文件哈希 |
| `wan_2.1_vae.safetensors` | 253,815,318 | `models/vae/` | 本机已有Wan2.1 BF16 VAE；头部与Wan2.1格式相符，适合先复用 |
| `Wan2_1_VAE_bf16.safetensors` | 253,806,278 | `models/vae/` | A/C模板指定的另一打包；非字节相同文件。若复用现有VAE失败或要严格复现模板，再补此文件 |
| `clip_vision_h.safetensors` | 1,264,219,396 | `models/clip_vision/` | A/B/C官方图使用；本机没有，按必下载计 |
| `lightx2v_I2V_14B_480p_cfg_step_distill_rank64_bf16.safetensors` | 738,005,744 | `models/loras/` | A的Base快速模板及B/C快速模式可用；A独立Distilled模板不需要 |
| `sdpose_wholebody_fp16.safetensors` | 1,916,645,792 | `models/checkpoints/` | 已有，可供B/D用；A/C端到端不需要 |

首选国内仓库：[Comfy-Org/Wan-Animate-2（魔搭）](https://modelscope.cn/models/Comfy-Org/Wan-Animate-2)。共享组件权威备份为[同名HF仓库](https://huggingface.co/Comfy-Org/Wan-Animate-2)。现有VAE来源格式可对照[Wan2.1重打包仓库](https://modelscope.cn/models/Comfy-Org/Wan_2.1_ComfyUI_repackaged)。

### A：Animate 2主模型（互斥选择）

| 精确文件名 | 字节 | 选择与新增下载总量（复用T5/VAE） |
| --- | ---: | --- |
| `wan_animate_2_distill_int8_convrot.safetensors` | 16,653,175,528 | **首选**。加CLIP Vision共17,917,394,924字节，约17.92GB |
| `wan_animate_2_int8_convrot.safetensors` | 16,653,175,528 | Base；另加快速LoRA时新增共18,655,400,668字节，约18.66GB |
| `wan_animate_2_distill_bf16.safetensors` | 32,789,894,104 | 高精度替代，不适合本机起步；加视觉共34.05GB |
| `wan_animate_2_bf16.safetensors` | 32,789,894,104 | Base高精度；不与Distilled混用 |
| `Distilled/Wan-Animate-2-14B-TURBO-Q3_K_M.gguf` | 8,584,584,160 | 社区省内存后备；加视觉共9,848,803,556字节，约9.85GB；须专用架构loader |
| `Distilled/Wan-Animate-2-14B-TURBO-Q4_K_S.gguf` | 10,435,156,960 | 较高精度后备；加视觉约11.70GB，运行激活仍可能挤出12GB |
| `Distilled/Wan-Animate-2-14B-TURBO-Q4_K_M.gguf` | 11,338,734,560 | 加视觉约12.60GB，不代表12GB显存可全驻留 |

官方safetensors放`models/diffusion_models/`，使用UNETLoader；GGUF应放专用loader可识别的`models/unet/`或其注册目录，不把仓库的`Distilled/`路径当成必须保留的模型类别。

官方权重：[魔搭](https://modelscope.cn/models/Comfy-Org/Wan-Animate-2)、[HF](https://huggingface.co/Comfy-Org/Wan-Animate-2)。社区GGUF：[魔搭](https://modelscope.cn/models/realrebelai/Wan-Animate-2_GGUFs)、[HF](https://huggingface.co/realrebelai/Wan-Animate-2_GGUFs/tree/main/Distilled)。这些镜像目录已直连读到文件大小与SHA256；不表示大文件传输速度已测试。

若额外补模板指定VAE，首选A新增总量为18,171,201,202字节，约18.17GB。冷启动完整A组件（主模型、视觉、文本、模板VAE）共24,907,108,099字节，约24.91GB。

首选A主模型镜像公布SHA256：`d2e566ecac3f164cb1a6b63dc7d868d6678c9affa49fbceb3abe4f9458f89c8a`。视觉编码器：`64a7ef761bfccbadbaa3da77366aac4185a6c58fa5de5f589b42a65bcc21f161`。后续下载后仍需核验，不能只检查文件名。

### B：第一代Animate主模型（互斥选择）

| 文件 | 字节 | 判断 |
| --- | ---: | --- |
| `Wan2.2-Animate-14B-Q3_K_S.gguf` | 7,969,675,072 | 更省内存；细节损失待比较 |
| `Wan2.2-Animate-14B-Q3_K_M.gguf` | 8,630,769,472 | 12GB下的建议起步精度 |
| `Wan2.2-Animate-14B-Q4_K_S.gguf` | 10,592,753,472 | 可能需要更多卸载 |
| `Wan2.2-Animate-14B-Q4_K_M.gguf` | 11,496,331,072 | 权重已接近显存容量，不能按文件大小判断可运行 |
| `wan2.2_animate_14B_int8_convrot.safetensors` | 18,413,068,672 | 官方量化替代，卸载更重 |
| `wan2.2_animate_14B_bf16.safetensors` | 34,549,787,368 | 原始精度，不建议本机起步 |
| `wan2.2_animate_14B_relight_lora_bf16.safetensors` | 1,436,673,432 | 可选重打光LoRA，不替代主模型 |

GGUF来源：[QuantStack魔搭](https://modelscope.cn/models/QuantStack/Wan2.2-Animate-14B-GGUF)、[QuantStack HF](https://huggingface.co/QuantStack/Wan2.2-Animate-14B-GGUF)。官方BF16/INT8/relight：[魔搭原仓名](https://modelscope.cn/models/Comfy-Org/Wan_2.2_ComfyUI_Repackaged)、[HF现仓名](https://huggingface.co/Comfy-Org/Wan-2.2/tree/main/split_files)。GGUF放`models/unet/`，官方主模型放`models/diffusion_models/`。

官方旧教程还列 `Wan2_2-Animate-14B_fp8_e4m3fn_scaled_KJ.safetensors`，此次对应旧文件链接未成功核实，不给它编造精确大小或作为推荐下载项。已确认的官方INT8和社区GGUF可替代选型，不需要下载Wan2.2普通I2V的high/low-noise双模型；它们不是Animate模型。

采用Q3_K_M + 已有SDPose + 新SAM3预处理时，新增主模型、视觉、SAM3共11,640,535,716字节，约11.64GB；加快速LoRA约12.38GB；再加可选relight约13.82GB。Move不需要分割，主模型与视觉共约9.89GB。原样复现旧模板的DWPose/SAM2开销另算，不与上述适配路线混算。

### C：SCAIL-2主模型与可选LoRA

| 文件 | 字节 | 选择 |
| --- | ---: | --- |
| `wan2.1_14B_SCAIL_2_int8_convrot.safetensors` | 16,654,506,256 | 推荐精度候选，仍须卸载 |
| `wan2.1_14B_SCAIL_2_fp8_scaled.safetensors` | 17,694,586,857 | 另一原生选择，不能保证比INT8省时 |
| `wan2.1_14B_SCAIL_2_fp16.safetensors` | 32,794,040,328 | 不建议本机起步 |
| `wan2.1_14B_SCAIL_2_nvfp4_mxpf8_mix.safetensors` | 11,023,570,536 | 混合精度；4070Ti执行效率/兼容性未验证，暂不选 |
| `wan2.1_SCAIL_2_DPO_lora_bf16.safetensors` | 1,226,936,552 | 可选细节增强 |
| `wan2.1_SCAIL_2_relight_lora_bf16.safetensors` | 1,226,936,552 | 可选替换融合 |

主模型放`models/diffusion_models/`，LoRA放`models/loras/`。首选[Comfy-Org/SCAIL-2魔搭](https://modelscope.cn/models/Comfy-Org/SCAIL-2)，权威备份[HF](https://huggingface.co/Comfy-Org/SCAIL-2)。原始官方训练格式是另一打包，采用Comfy原生重打包后不需要额外下载整个训练checkpoint再转换。

复用T5/VAE，新增INT8、视觉、SAM3共19,664,272,500字节，约19.66GB；按官方快速图加LightX2V和DPO共21,629,214,796字节，约21.63GB；再加relight约22.86GB。普通基线可绕过LoRA节点，但不能继续用快速模式的少步数参数。

### 预处理文件与复用限制

| 文件/组合 | 字节 | 路径类别与用途 |
| --- | ---: | --- |
| `sam3.1_multiplex_fp16.safetensors` | 1,745,546,848 | `models/checkpoints/`；C官方自动分割，或B适配后的分割 |
| 现有`sam2.1_hiera_small.pt` | 184,416,285 | `models/sam2/`；原PyTorch格式，不能直接选入Kijai safetensors loader |
| 现有`sam2.1-hiera-small/model.safetensors` | 184,305,280 | `models/LLavacheckpoints/`内完整Transformers目录，config/processor文件存在；现场VLM SAM2节点未加载，不能计为可用分割链 |
| `sam2.1_hiera_small-fp16.safetensors` | 92,181,820 | `models/sam2/`；Kijai loader选择small且fp16/bf16时实际寻找此名，本机未有 |
| `sam2.1_hiera_small.safetensors` | 184,303,872 | Kijai FP32选项；与上述Transformers权重不能仅改名互换 |
| `sam2_hiera_large.safetensors` | 897,827,480 | Kijai另一可选分割精度/规模，非必下载 |
| `yolov10m.onnx` | 61,659,339 | B官方原始预处理检测器；Kijai预处理包通常放`models/detection/` |
| `vitpose_h_wholebody_model.onnx` | 420,252 | Kijai ViTPose-H入口，与下面外部数据必须同目录 |
| `vitpose_h_wholebody_data.bin` | 2,548,958,740 | ViTPose-H外部权重；只下小ONNX会失败 |
| `process_checkpoint/sam2/sam2_hiera_large.pt` | 897,952,466 | B原始脚本用，非Kijai safetensors loader文件 |

SAM3：[魔搭](https://modelscope.cn/models/Comfy-Org/sam3.1)、[HF](https://huggingface.co/Comfy-Org/sam3.1)。Kijai SAM2：[魔搭](https://modelscope.cn/models/Kijai/sam2-safetensors)、[HF](https://huggingface.co/Kijai/sam2-safetensors)。检测/原始SAM2：[Wan-AI魔搭](https://modelscope.cn/models/Wan-AI/Wan2.2-Animate-14B)。ViTPose两文件：[Kijai魔搭](https://modelscope.cn/models/Kijai/vitpose_comfy)、[HF](https://huggingface.co/Kijai/vitpose_comfy/tree/main/onnx)。

第一代旧官方JSON两次调用DWPose：`yolox_l.onnx` + `dw-ll_ucoco_384_bs5.torchscript.pt`，分别绘制身体和脸；权重通常位于controlnet_aux包的`ckpts/`下。此次未取得这两个指定版本的精确字节与可信国内同文件镜像，不能给出“原样旧模板”的精确总下载量。可选ONNX姿态版`dw-ll_ucoco_384.onnx`不是同一文件；不要混算。推荐的SDPose适配路线没有此缺口，也不需要额外DWPose权重。

ViTPose-H两文件加YOLO共2,611,038,331字节；再加原始SAM2 large共3,508,990,797字节，仅为另一套前处理，不应与SDPose/SAM3路线叠加采购。FLUX增强retarget不在起步清单中，未核价/核大小。

## 12GB显存、480/720与速度边界

- 文件体积不是显存峰值。模型权重、反量化工作区、KV/动作缓存、VAE、激活与Windows显示占用都会竞争显存。A/C的16.65GB INT8主模型不能全驻留12GB，需要ComfyUI内存管理分段卸载；48GB RAM提供尝试空间，不保证无换页或OOM。
- A节点自身说明：832×480、81帧的BF16动作缓存约12.5GB系统RAM，随面积/时长增长；INT8缓存约减半、INT4约减到四分之一。这是实现方说明，未在本机测量。33帧480×704的缓存更小，故优先短预览。多窗口缓存会累积，不能一次无限延长。
- A的CPU缓存可减少每步重复计算驱动分支，但有CPU/GPU传输成本。“大致减半”是节点说明的方向，不是4070Ti计时承诺。INT8主模型卸载可能抵消少步数收益。
- 480起步：480×704、33帧、25fps、1.32秒，batch=1；通过后49帧，再到81帧（3.24秒）。这些是验证阶梯，不是已知最大支持长度。第一代可从同样33帧开始。
- A/B原生720实验：720×1040，长宽均16整除，尽量保持原片比例，必要时补边。相对480×704面积约2.22倍；显存与时间不一定线性，注意力与卸载可使代价增长更多。
- C官方要求32整除，选704×1024或736×1056，704档再缩放到交付720；不把直接缩放说成模型生成更多真实细节。
- 原片600×868，720短边输出本身包含放大；是否值得原生720须以480合格结果对照。12GB下优先33帧720实验，不承诺81帧720，更不承诺359帧整片一次生成。
- 原片25fps/359帧/14.36秒，输出维持源fps与时间映射。不能按官方示例16/24fps直接导出25fps而不重采样；否则节奏、时长会变。各段长度遵循4n+1与模型续接规则，去除重叠帧，最后严格裁到359帧。
- A续接通常使用1帧锚定；第一代有`continue_motion_max_frames`，C官方默认5帧重叠。不能用一套简单拼接参数套全部模型。
- 现有VACE约563秒/33帧的计时仅能当成本机历史基线。没有A/B/C本机同条件性能证据；不能填写确定的“每秒生成速度”或预计14秒全片耗时。
- VACE曾观察到短时间VAE分块重影，完整解码同latent后消失。新模型同用Wan2.1 VAE，短预览优先完整解码；720是否可完整解码待实测，不能承诺沿用时间块16不会有问题。

## 后续搭建步骤（本次未执行）

1. 新建独立评估工作流副本，使用本机 `video_wan_animate2_distilled.json`，保留既有VACE工作流。先预检执行节点与模型路径，不提交任务。
2. 只准备首选A的主模型与CLIP Vision，共17.92GB；复用已有UMT5和Wan2.1 VAE。模型下载后比对大小和SHA256。若严格复现模板，再补253.81MB的模板VAE。不要下载Base、BF16、GGUF、LoRA全部备选。
3. 使用魔搭仓库的文件页/resolve链接逐个直连下载；后续下载进程要显式禁用系统/软件代理并验证实际请求路径。例如Python下载器用`ProxyHandler({})`或requests的`trust_env=False`；若用curl须显式`--noproxy "*" --proxy ""`。本次仅元数据探查使用禁代理连接，不据此宣称已验证大文件下载速度。禁用内置自动补模型，以免其绕回HF或代理。
4. 模型放对应类别目录，刷新模型列表/页面；原生A不因增加权重就必须重启。若服务列表无法刷新再安排重启，不能直接抢占其他对话的GPU任务。新增GGUF专用loader或B旧模板前处理包才需要单独安装与重启流程。
5. `UNETLoader`选择distill INT8；UMT5类型`wan`；VAE选择已有Wan2.1；CLIP Vision选H。`WanAnimate2Cache`改CPU/INT8，batch=1。采用该蒸馏模板现有10步、LCM/simple、CFG1、shift5配置作为Comfy起点；它与原始官方Diffusers的Euler配置不同，不跨实现强行替换。此模板不叠加LightX2V。
6. 身份输入独立奶娃女仆图，驱动输入原片前33帧RGB。保证全身构图与角色尺度接近，必要时仅为中央舞者取框/补边以排除鲸鱼，再明确该操作改变了取景范围。A无需骨架；不要接既有SDPose骨架视频。
7. 所有输入/条件/输出统一480×704；外观提示描述奶娃特征与简单背景，驱动分支提示描述跳舞动作。角色保持闭嘴、不生成人类头发，固定镜头；不能依赖负向提示在CFG1下强制消除露齿。不开音频连接，CreateVideo fps取源视频组件的25fps。
8. 完成只读预检后，另次获得执行授权再生成短预览。通过后测试另一段含抬腿/交叉手臂的33帧，随后做两个带续接的短段，最后才验证720与全片。
9. 主角合格后处理鲸鱼区域：若需要保留原背景，单独遮罩替换/修补该区域；若改池塘，独立制作趴地青蛙并合成。无明显动作需求的趴地配角可用稳定图层，不必用人类舞蹈模型驱动。遮挡、接触阴影与地面位置单独验收。

如果用户选择保留原背景，改走B：Q3_K_M模型 + 已有SDPose身体 + 新SAM3追踪主角 + 膨胀遮罩覆盖原发型/四肢 + `WanAnimateToVideo`的背景/遮罩输入。先做33帧Mix测试，核对遮罩外背景稳定与主体形态空间；不要让过小的人形遮罩夹住梨形奶娃。具体SDPose/SAM3适配接线和质量均待下一次验证。

## 短预览验收与停止条件

| 项目 | 首轮通过标准 |
| --- | --- |
| 身份 | 抽查0/8/16/24/32帧并连续播放：黄色无发、梨形连续头身、绿圆眼、奶油肚皮、黑白女仆装；无黄发人类化、无露齿笑、无明显身份跳变 |
| 动作 | 与原片同时间并排检查重心、抬腿/落脚、手臂方向、转身与节奏；不能只看“也在跳舞”。明显动作忽略、左右肢体错误或脚滑不通过 |
| 时间 | 33帧、25fps、1.32秒，无意外音轨；动作时间不靠改变播放fps对齐 |
| 图像 | 无灰屏、黑屏、首帧严重模糊、重影/多肢体、频繁闪烁；平滑头部与衣服边缘稳定 |
| 替换模式额外 | 遮罩外背景与鲸鱼区域稳定、原发型及人体边缘不残留、人物脚底与地面接触合理；“鲸鱼变青蛙”单独验收 |
| 资源 | 记录峰值显存/RAM、加载/采样/解码时间、卸载或换页、错误日志；成功但耗时无法接受也要重新决策 |
| 长片 | 两段接缝无重复/跳帧、曝光和身份漂移；全片最终359帧/14.36秒 |

不得把节点执行成功等同于合格。若Animate 2 GGUF能出片但不跟动作，先核实实际加载架构，不能先盲加步数。若身份或闭嘴失败，先比较构图、参考与驱动表情，再决定高精度/新模型；不先用720放大掩盖身份错误。

## 证据与尚未解决事项

- 官方模式与第一代流程：[Comfy教程](https://docs.comfy.org/tutorials/video/wan/wan2-2-animate)、[官方JSON](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_wan2_2_14B_animate.json)、[原始预处理指南](https://github.com/Wan-Video/Wan2.2/blob/main/wan/modules/animate/preprocess/UserGuider.md)。
- Animate 2发布、硬件示例：[官方实现](https://github.com/Wan-Video/Wan-Animate-2)。其原始720配置面向8×A800，不能引用为12GB性能证据。
- Animate 2模板：[Base](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_wan_animate2.json)、[Distilled](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_wan_animate2_distilled.json)。本机Base实际含StartLoop/EndLoop，与部分说明文本仍称“循环未合并”不一致；应以现场图和节点为准。Distilled图仍可手动续接。
- Animate 2 GGUF架构限制：[发布者说明](https://huggingface.co/realrebelai/Wan-Animate-2_GGUFs/blob/main/README.md)、[额外loader仓库](https://github.com/RealRebelAI/Rebels_w3a8_Loader)。这是发布者声明加本机缺失核查，未复现该失败。
- SCAIL-2能力、mask语义：[模型作者实现](https://github.com/zai-org/SCAIL-2)、[官方Comfy INT8替换模板](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_wan21_scail2_character_replacement_int8.json)。
- 第一代可选ViTPose前处理：[作者节点包](https://github.com/kijai/ComfyUI-WanAnimatePreprocess)；SAM2加载格式：[作者代码](https://github.com/kijai/ComfyUI-segment-anything-2/blob/main/nodes.py)。
- 大小证据API格式：`https://modelscope.cn/api/v1/models/{owner}/{repo}/repo/files?Revision=master&Recursive=true`；ViTPose可加`Root=onnx`。本次已读取上列仓库对应目录；本机HF禁代理元数据访问超时，魔搭元数据直连成功。未证明HF永久不可用。
- 有Windows AMD/ROCm灰屏的[上游报告](https://github.com/Comfy-Org/ComfyUI/issues/16668)，其中作者已撤回不合法T2V对照的推断；不能把它当作本机NVIDIA v0.43必失败的证据。
- 已读取历史事实：[VACE外观混入](../issues/2026-10-31-vace-motion-reference-appearance-leak.md)、[SDPose腿部与VAE解码对照](../issues/2026-10-31-sdpose-anime-leg-detection.md)，以及项目素材包的`optimization-v2/run_trace.md`。未读取其他聊天。

仍待实测：A/B/C的12GB峰值及卸载效率、奶娃形态与闭嘴保持、全片节奏/续接、720质量收益、青蛙区域替换、GGUF特定loader与当前fork兼容性。未确认DWPose指定TorchScript文件精确下载量，因此不将旧模板原样安装作为已完成搭建方案。
