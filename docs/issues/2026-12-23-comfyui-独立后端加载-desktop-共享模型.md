# 2026-12-23 ComfyUI 独立后端加载 Desktop 共享模型

## 1. 现象与触发条件
奶蛙吃堡 S04 独立启动 ComfyUI 后，首次提交在模型校验阶段退回，未分配任务 ID。

## 2. 影响范围
依赖 Desktop 共享权重的工作流可能在采样前被拒绝，即使所需文件已在磁盘上。

## 3. 证据链条
S04 日志记录 LoRA 和潜空间放大模型列表为空。磁盘上有两份 H3 Turbo LoRA 和 3D 放大权重。Desktop 生成的实例配置包含对应目录。

## 4. 根因分析
首次独立启动未加载 Desktop 的共享模型路径。当前版本的 main.py 读取自身目录的 extra_model_paths.yaml 及命令行显式传入的配置。仅使用同一虚拟环境不会自动导入 Desktop 实例配置。

## 5. 解决与规避措施
在目标实例中进入包含 `main.py` 和 `.venv` 的目录。以下 PowerShell 只定位配置，不启动进程。

```powershell
$desktop = Join-Path $env:APPDATA 'Comfy Desktop'
$root = (Get-Location).Path
$instances = @(Get-Content (Join-Path $desktop 'installations.json') -Raw -Encoding utf8 | ConvertFrom-Json | Where-Object { $_.installPath -and (Join-Path $_.installPath 'ComfyUI') -eq $root })
if ($instances.Count -ne 1) { throw '请核对当前主程序目录和 Desktop 实例' }
$cfg = Join-Path $desktop "instance-model-paths/$($instances[0].id).yaml"
if (!(Test-Path -LiteralPath $cfg -PathType Leaf)) { throw '缺少该实例的模型配置，请核对 Desktop 设置' }
```

核对配置里的 `base_path`、`loras`、`latent_upscale_models` 等目录。保留原有启动参数，在同一个 PowerShell 会话的启动命令中追加 `--extra-model-paths-config "$cfg"`。不要手改 Desktop 生成的 YAML，也不要拿另一个实例的配置替代。若需自定义配置，先确认运行进程能解析其中的环境变量。

提交前从目标端口读取 `/object_info/MieTelaAddLoRA` 和 `/object_info/LatentUpscaleModelLoader`，分别核对 `lora` 与 `model_name` 的可选值是否包含工作流中的完整相对文件名。若已全部匹配，继续排查实际错误响应，避免重复下载模型。

## 6. 验证结果与未决事项
本机按安装路径成功定位实例 YAML，核对了共享目录映射。S04 使用自定义共享配置启动后，节点列表中已能匹配两份 LoRA 和放大权重。此次只读核对确认模型可见，后续提交失败的原因仍需查看对应的 HTTP 响应。
