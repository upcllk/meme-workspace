# 本地 ComfyUI 生图

## 路由与检查

当用户明确指定使用本地工作流时，使用本地开源模型，不将任务转到付费 API 或 Comfy Cloud。优先使用已连接的 `mcp__comfy_local` 工具；无工具时使用 `comfy` CLI，执行命令明确传 `--where local`。先调用 `server_info`，确认实际目标、显卡和运行状态；重型任务前检查显存及队列，不取消其他任务。

模型盘点必须查看各目录中的实际文件。`search_models({})` 只列模型目录，不能证明有对应权重。检查 `checkpoints`、`diffusion_models`、`text_encoders`、`vae`、`unet_gguf` 等。姿态检测权重和视频模型不能代替参考图编辑模型。

## 首轮候选与依赖

提供 [Klein 4B 单参考图蓝图](../comfy/blueprints/naiwa-scarf.yaml)，由官方 `image_flux2_klein_image_edit_4b_distilled` 模板分解得到 [编辑片段](../comfy/fragments/klein-edit.json)，保留 [模板源文件](../comfy/blueprints/klein-edit.template.json) 便于追溯。另有依据本机核心节点 schema 编写的 [参考图加载片段](../comfy/fragments/load-reference.json)。

这是已完成单参考换装测试的首轮方案，不代表已证明优于其他模型。选择理由：支持参考图编辑、4 步采样、提供 FP8 权重；[Comfy 官方说明](https://blog.comfy.org/p/flux2-klein-4b-fast-local-image-editing) 支持其用于低显存本地图片编辑。其他机器仍须实际验证，不能照搬官方其他显卡的速度。蓝图把文字编码器放 CPU，以减少显存占用，可能增加耗时。

模板在 2026-10-31 的首次本机检查中缺少以下三个文件，节点均已存在；总下载量约 12.5 GB（十进制）。本次经用户确认后已下载并逐个通过官方 SHA256 校验。其他机器仍须重新检查依赖；缺失时先征得下载同意，不自动安装第三方节点或升级 ComfyUI。

| 本地模型目录 | 文件 | 来源 |
|---|---|---|
| `diffusion_models` | `flux-2-klein-4b-fp8.safetensors`，约 4.07 GB | [BFL FP8 权重](https://huggingface.co/black-forest-labs/FLUX.2-klein-4b-fp8/blob/main/flux-2-klein-4b-fp8.safetensors) |
| `text_encoders` | `qwen_3_4b.safetensors`，约 8.04 GB | [Comfy Org 文字编码器](https://huggingface.co/Comfy-Org/Flux-2-Klein-4B/blob/main/split_files/text_encoders/qwen_3_4b.safetensors) |
| `vae` | `flux2-vae.safetensors`，约 0.34 GB | [Comfy Org VAE](https://huggingface.co/Comfy-Org/Flux-2-Klein-4B/blob/main/split_files/vae/flux2-vae.safetensors) |

下载用 `download_model` 指定对应的 `relative_path`，异步等待后重新查询模型列表、验证工作流；目录枚举缓存未刷新时先重新查询，不立即重启正在工作的服务。发现文件缺失或验证失败时停止提交。

用户要求直连时，先检查系统代理与 TUN 状态。仅清除 `HTTP_PROXY` 等变量不足以证明绕过 Windows 系统代理；本次下载使用显式 `trust_env=False` 的 HTTP 客户端，TUN 已确认关闭，没有修改 Clash 设置。原站不可达时可使用以下同仓库魔搭入口，下载后按官方 SHA256 验证内容，不仅比较文件名。模型的下载路线与后续本地 ComfyUI 推理是两件事，下载完成后推理不依赖代理。

| 文件 | 可选直连入口 | 官方 SHA256 |
|---|---|---|
| `flux-2-klein-4b-fp8.safetensors` | [魔搭 BFL 仓库](https://modelscope.cn/models/black-forest-labs/FLUX.2-klein-4b-fp8) | `97ed34fe0567e436200f2faee3939b88f2b5d99f8af2a4dc16532c4245c0ccb6` |
| `qwen_3_4b.safetensors` | [魔搭 Comfy Org 仓库](https://modelscope.cn/models/Comfy-Org/Flux-2-Klein-4B) | `6c671498573ac2f7a5501502ccce8d2b08ea6ca2f661c458e708f36b36edfc5a` |
| `flux2-vae.safetensors` | [魔搭 Comfy Org 仓库](https://modelscope.cn/models/Comfy-Org/Flux-2-Klein-4B) | `868fe7b343cc8f3a19dbcfcafbc3d5f888802be3f89bd81b65b3621a066ce8f3` |

上述 SHA256 取自表中对应 Hugging Face 官方文件页面，区别于 Xet hash。同名 `flux2-vae.safetensors` 在其他仓库可能具有不同大小及内容，不凭文件名认定为本次同一文件。

## 背景、清晰度与原生透明

用户要求带背景成品时，直接生成所需场景或摄影棚背景，保留自然接触阴影，不经过色键抠图。透明图则优先提高原始生成分辨率，再抠图或缩小成品；不要把已有 768 图简单放大后称为新增细节，也不把色键边缘变硬等同于提升原始生图精度。

用户强调清晰度时可运行 [高清背景与色键对照蓝图](../comfy/blueprints/naiwa-quality-check.yaml)。它以同一参考图和种子生成带浅灰背景、洋红背景各一张，采用 4 步采样和 `megapixels: 2.36`；本机实际输出为 1600×1600。这里的节点按 `megapixels × 1024 × 1024` 计算，再按 64 像素对齐，不能按十进制直接推断宽高。任务 `0cabebb3-ee06-4a7e-a16c-cb202e9c8a7b` 的两张图已在本机成功生成，总执行约 56.8 秒；洋红版后处理获得有效 alpha、边框透明。提示词和分辨率同时改变，围巾样式也发生变化，不能将视觉差异全部归因于分辨率。带背景版没有色键处理造成的边缘色溢；高分辨率抠图版仍需检查脚边阴影和轮廓。

当前 FLUX.2 Klein 使用的 VAE 解码器输出权重为 `[3, 128, 3, 3]`，只产生 RGB。提示词写透明不会增加第四通道。需要原生透明时，可评估 [Qwen-Image 2.1 官方 RGBA 工作流](https://github.com/Comfy-Org/docs/blob/main/tutorials/image/qwen/qwen-image-2-1.mdx)，并使用其专用 RGBA VAE；当前 Klein 的 VAE 和文字编码器不能直接替代。

本机 Qwen 的具体模型、官方哈希、精简工作流和实测状态见 [Qwen 原生透明分支](qwen-native-alpha.md)，仅在准备或运行该分支时读取。

截至 2026-10-31 的候选路线如下，均尚未在本机实测 Qwen 生图，文件体积不能当作总显存需求：

- [Comfy 官方量化文件](https://huggingface.co/Comfy-Org/Qwen-Image-2.1)：Turbo INT8 ConvRot 主模型约 7.26 GB；可先评估现有核心节点和分阶段卸载，省去 GGUF 插件兼容迁移。另需 Qwen3-VL 8B 编码器与约 676 MB 的专用 VAE；提示词增强模型是另一份权重，首轮可评估绕过增强器以减少开销。
- [GGUF 维护者的 Turbo 量化版](https://huggingface.co/molbal/Qwen-Image-2.1-Turbo-GGUF)：Q4_K_M 主模型约 4.47 GB，Q6_K 约 6 GB，模型说明保留 RGBA 输出。适合进一步压低权重占用，但本机 `comfyui-gguf-reboot 26.08.05` 的 `IMG_ARCH_LIST` 没有 `qwen_image21`，需先升级兼容版本并验证；[维护者当前源码](https://github.com/molbal/ComfyUI-GGUF/blob/main/loader.py) 已包含该架构。不要因已安装 GGUF 节点就认定任意新 GGUF 模型可加载。
- [Unsloth 的 Qwen-Image 2.1 GGUF](https://huggingface.co/unsloth/Qwen-Image-2.1-GGUF) 是另一条量化路线，其示例还需要独立文字编码器和 VAE；不能将 stable-diffusion.cpp 的可运行示例直接当作本机 ComfyUI 插件已兼容。

本机 12 GB 显存、约 48 GB 系统内存具有尝试量化和 CPU 卸载的条件，但尚不能承诺 Qwen 的运行速度、2K 稳定性或边缘质量。建议从 batch 1、约 1024 分辨率、分阶段加载/卸载编码器开始，必要时使用经过验证的 VAE 分块解码。原生 alpha 可以避免色键抠图这一步，但仍须实测边缘。下载额外模型和执行第三方插件升级前，按相应工具与用户授权处理，不自动改动当前已验证环境。

## 参考图与执行

1. 阅读三视图及说明，普通单角色生成从三视图中提取完整正面，避开其他视图及文字。透明参考图先合成到中性纯色底，避免加载时透明区域变黑。这仅是工作输入，不覆盖图库原图。可用 [prepare_reference.py](../scripts/prepare_reference.py) 显式指定裁剪框：在 `comfy/` 目录执行 `python ../scripts/prepare_reference.py ../references/base/naiwa-reference-board.png outputs/naiwa-reference-front.png --crop 20 135 555 1000 --size 768`。该框只适用于当前基准图，换图后重新观察。中间文件放在本 Skill 的 `comfy/outputs/`（已忽略）或用户指定项目。
2. 用 `upload_file(overwrite=false)` 上传正面参考图，使用返回的服务端文件名。在 [comfy.yaml](../comfy/comfy.yaml) 中设置 `vars.reference_image`、`prompt`、`seed` 和 `megapixels`；本机路径不写入共享配置。当前默认测试为单个奶娃、蓝围巾、洋红色背景、约 0.6 MP、种子 42。
3. 在 Skill 的 `comfy/` 目录编译：`comfy --json workflow compose blueprints/naiwa-scarf.yaml`。只改蓝图、片段参数或项目变量，不手改模板和编译产物。该目录已有 `project/1` 配置，无须在工作区根目录初始化 Comfy 项目。
4. `validate_workflow` 必须通过，确认没有付费节点后用 `run_workflow(wait=false)` 提交；保留 `prompt_id`，用 `job` 查询完成并 `fetch_outputs` 保存。CLI 对应为 `comfy --json run --workflow blueprints/naiwa-scarf.compiled.json --where local`，等待和下载也明确指定本地。缺模型时不靠反复提交测试。
5. 展示原始结果并逐项检查：主体数量、五官身份、双眼状态、身体完整、服装是否生效、背景是否便于分离。若结果正确，再检查透明输出。记录实际用到的模型、参数、耗时与观察到的偏差；不将结构校验当作画质验证。

## 纯色背景与透明输出

普通角色图优先选择角色、服装和道具中不存在的颜色。奶娃为黄色身体、绿色眼睛，默认测试洋红色 `#FF00FF`，不使用绿幕；有粉紫色服装时重新选色。提示词要求背景纯色、无渐变、无投影、无纹理，主体完整且不触边。这个蓝图的 VAE 输出为 RGB，不承诺原生透明图。

生成后运行 [chroma_key.py](../scripts/chroma_key.py)；使用装有 Pillow 的 Python，避免向 ComfyUI 环境安装无关依赖。从 Skill 的 `comfy/` 目录执行：

```powershell
python ../scripts/chroma_key.py outputs/raw.png outputs/transparent.png --color auto --threshold 45 --softness 80
```

脚本默认从四角的小块区域采样实际背景色；模型不一定精确输出提示词指定的 RGB，不直接把提示词色值当作图片色值。自动采样要求四角确为背景，主体触边或四角不是背景时，观察图片后用六位 RGB（例如 `--color E50893`）明确指定。脚本按颜色距离生成 alpha，将软边和去色限定在背景周围两像素范围，避免改坏前景内部的暗色过渡，拒绝覆盖已有输出。`alpha_extrema` 应包含 0，且主体应存在不透明区域；这只是数值检查。必须在浅、深背景下查看边缘、手指、眼睛与服装。脚本会去掉所有接近背景色的像素，包括同色前景，因此选色是前提；光晕、阴影、透明材质或不均匀背景可能需要调整参数、重生成或使用经过确认的分割方案。保留原图，不把未抠干净的图称为完成。

主体替换保留原背景，不运行上述抠图。

## 多参考图与能力边界

当前蓝图只有一条实际连接的参考图分支，只验证单参考换装和微调。官方模板中的第二个 `LoadImage` 没有连接到输出；文件出现两个输入不代表两张参考图都生效。

用户要求同时参考场景、奶娃身份或表情时，先扩展并验证多图分支：各图经缩放及 VAE 编码后，按官方多参考图方式串接到正负 `ReferenceLatent` conditioning；明确各图职责，并检查它们均可达采样和保存节点。也可另选实际支持多图输入的本地编辑模板，但须重新确认模型、内存与依赖。不得将多图静默拼接、忽略用户参考或声称当前蓝图已支持复杂多人替换。像素级局部锁定、复杂遮挡、稳定人物对应和透明边缘均需单独实测。

## 当前验证状态

2026-10-31：三个模型已下载并分别通过上述官方 SHA256 校验；19 节点工作流通过本机预检（0 错误、0 警告、无付费节点），无须升级或重启 ComfyUI。任务 `0eafc40b-e9b2-4516-8442-bb6ef61c33b3` 成功输出 768×768 图片；服务执行日志从 `execution_start` 到 `execution_success` 约 21.1 秒，包含本次执行开销，不承诺后续固定耗时。

观察到单个黄色梨形奶娃、浅色肚皮、绿色双眼、黑色瞳孔、小弧线嘴、完整深色手脚，蓝围巾生效。实际背景采样为 RGB `(232, 7, 151)`，没有精确遵循提示词的 `(255, 0, 255)`；按实际色值抠图后，alpha 同时包含 0 和 255，画布外边框完全透明，并在浅灰与深灰底上查看了完整角色。轮廓仍有少量色溢，当前结果适合验证流程，不作为精修边缘的保证。

合成图与真实生成图均已检查绿色前景、前景内部颜色与 alpha 保留、拒绝覆盖。当前端到端验证范围为单参考图换装和纯色背景抠图；多参考主体替换、复杂多人对应和其他画风尚未实测。
