# Qwen-Image 2.1 Turbo 原生透明测试

本方案用于在本地 ComfyUI 中验证模型直接输出 RGBA，避免先生成色键背景再抠图。它与 [Klein 工作流](comfy-local.md) 是不同的模型分支；实际通过测试前，不将默认后端改成 Qwen，也不将存在第四通道当作背景已经透明。

## 模型与下载

来源为 [Comfy 官方模型仓库](https://huggingface.co/Comfy-Org/Qwen-Image-2.1)。本次采用 Turbo INT8 主模型、INT8 编码器及专用 VAE，共 `17,283,095,877` 字节（约 17.3 GB，十进制）。无需提示词增强模型，也不使用 Turbo LoRA、GGUF 插件或付费 API。

| 目录 | 文件 | 字节数 | 官方 SHA256 |
|---|---|---:|---|
| `diffusion_models` | `qwen_image_2.1_turbo_int8_convrot.safetensors` | 7256787829 | `8144a0182964aa8403ad6dbc011db837304167d235161b9aabaa8532e967314c` |
| `text_encoders` | `qwen3vl_8b_int8_convrot.safetensors` | 9350798360 | `8bfd0f6e12abf2d2d697ecc888e5e90b0d6741d6708f05799f53afa560452e8f` |
| `vae` | `qwen_image_2.1_vae_bf16.safetensors` | 675509688 | `bb21f7473051e1ac368515dd3f2e15cd44d7a11748ee8823e1ddca3e4876b7c9` |

哈希来自上述仓库的三个官方文件页面，不使用 Xet hash 代替 SHA256。可从 [魔搭同仓库镜像](https://modelscope.cn/models/Comfy-Org/Qwen-Image-2.1) 下载对应目录文件；分段下载必须验证 Range、完整长度与最终哈希，完成校验后再发布为模型文件，不覆盖已有权重。原站本次直接请求超时后才使用镜像；下载客户端显式 `trust_env=False`，本机 TUN 已确认关闭，没有更改 Clash 或系统代理设置。

## 工作流

[原生透明蓝图](../comfy/blueprints/naiwa-qwen-transparent.yaml) 使用 [编辑片段](../comfy/fragments/qwen-turbo-edit.json)。片段由 [官方 Turbo Image Edit 模板](../comfy/blueprints/qwen-turbo-edit.template.json) 分解，随后在维护的片段源码中移除了提示词增强、图像对比和尺寸切换分支：

`LoadImage → TextEncodeQwenImage21（图像参考及空 latent）→ 官方 8 步 sigmas + Euler / CFG 1 → VAEDecode → SaveImage`

- 蓝图共 13 个节点，使用直接编辑提示词，要求单个奶娃、蓝围巾、透明背景；不运行 `chroma_key.py`。
- 首轮编码分辨率为 1024，输出比例及画幅跟随第一张参考图，batch 为 1。使用 `images.image_1` 这一实际 Autogrow 输入，不使用裸 `images` 连接。
- 原生 VAE 负责四通道；Klein 的 VAE 及文字编码器不能复用。编码节点返回正向、负向和空 latent，采样连接它返回的 latent，而非四通道 SD1.5 的 `EmptyLatentImage`。
- KV cache 首轮放 CPU 内存，精度保持 `default`；文字编码器使用 ComfyUI 的默认设备管理，与主模型分阶段占用 GPU。不据文件大小推断显存峰值，也不承诺完全常驻显存。
- 官方模板虽然默认关闭提示词增强，但它仍携带额外 PE 权重的加载分支，本机静态预检会报告该文件缺失。明确移除这一分支后，首轮仅需上表三个文件。

在 Skill 的 `comfy/` 目录编译：

```powershell
comfy --json workflow compose blueprints/naiwa-qwen-transparent.yaml
```

检查实际模型、显存和队列；`validate_workflow` 通过后，按 [本地执行说明](comfy-local.md) 异步提交、等待、保存和展示结果。保留原始 RGBA PNG，不用合成预览替代交付文件。

## 验证要求与状态

检查实际尺寸、PNG 模式、alpha 分布和画布边框；RGBA 但 alpha 全为 255 仍是不透明图。把结果合成到浅、深背景上，检查轮廓、手指、眼睛、配饰、空隙及颜色污染，再与输入核对身份与修改范围。原生 alpha 不保证边缘一定精细，也不保证模型保留了全部输入细节。

2026-10-31：工作流已编译，预检只报告上表三个模型缺失，没有其他节点或连接错误；文件正在下载，尚未完成 Qwen 本机生图验证。下载与实测完成后更新本段。
