# 问题与经验记录

在这里记录跨项目可复用的问题调查与结论。单项目专属记录应归档在对应项目自己的文档目录，并遵循该项目的 `AGENTS.md`。

## 记录要求

每条记录说明问题现象、触发条件与影响范围、调查证据、根因（证据充分时）、处理方式、验证结果和遗留事项。区分事实、推断与未确认假设；敏感信息和凭据不得写入记录。

## 记录索引

- [WanAnimate 换角灵动感、身材锁定与背景动态实测](2026-12-26-wananimate-换角灵动感与背景动态实测.md)：对照 H3 轮廓、`WanAnimate2`（`1.15` vs `0.85`）与 `WanAnimateToVideo` v1（双 LoRA 提速 `6.1×` 及 5 组掩码），记录背影参考防穿帮、长镜接力与 v1 `background_video` 硬拷贝遮罩边的结论。

- [gdrive 插件限流、子进程鉴权丢失与 JSON 输出差异](2026-12-26-gdrive-插件限流、子进程鉴权丢失与-json-输出差异.md)：Antigravity gdrive 需在 Shell 包装器内直调，mutate mkdir --json 实际输出纯文本，readonly info --json 不含 md5Checksum，且共享 OAuth 项目易触发 403 限流。

- [yt-dlp 下载抖音视频时携带 Edge Cookie 仍返回 HTTP 403](2026-12-25-yt-dlp-douyin-edge-cookies-403.md)：记录 `yt-dlp 2026.10.21` 实测提取 Edge Cookie 后，默认及 `--impersonate chrome` 仍被抖音 Web 详情接口返回 403 的证据与边界。

- [角色图册索引写入报错 Errno 22](2026-12-24-角色图册索引写入报错-errno-22.md)：直接写入失败时，可用原生成器输出到同目录临时文件，核对差异后替换单个索引并校验。

- [雨夜车窗分层合成与运动复测](2026-12-24-雨夜车窗分层合成与运动复测.md)：把 Blender 车流与 Tela 人物分层，按相邻切点检查灯光位移，避免静止雨滴干扰。

- [Tela H3 车窗外景反向与停滞](2026-12-23-tela-h3-车窗外景反向与停滞.md)：分开核对角色和外景运动，对照动作参考、一采、二采及成片的窗外光点位移。

- [Tela H3 动作参考简模串入成片](2026-12-23-tela-h3-动作参考简模串入成片.md)：Blender 动作参考优先用轮廓图，灰模备用。先核对一采的画风和背景，必要时单独对照同画风尾帧。

- [Tela H3 手持道具跳变与动作参考核验](2026-12-23-tela-h3-手持道具跳变与动作参考核验.md)：对照原片与剪辑帧号，在采样期间核对实际引导帧，检查手部轨迹和道具出入画顺序。

- [ComfyUI 独立后端加载 Desktop 共享模型](2026-12-23-comfyui-独立后端加载-desktop-共享模型.md)：按安装目录匹配实例配置，提交前核对 Tela H3 的 LoRA 和放大模型。

- [VIDU Q4 参考音频未回显](2026-12-20-vidu-q4-参考音频未回显.md)：单段和双人分轨都未回显参考音频，附整幕原声与 Fish 换声对照。

- [H3 S07 摔门模糊与量化对比](2026-12-20-h3-s07-摔门模糊与量化对比.md)：同种子 576×1024 下 Q4 摔门细节优于 Q3，耗时相近，尾帧跳变仍存在。

- [独立打开试听页时相对路径录音无法播放](2026-12-20-独立打开试听页时相对路径录音无法播放.md)：本地项目内的播放测试不能覆盖单独复制页面的场景。交付离线试听页时嵌入音频，并在空目录验证。

- [faster-whisper 读取 MP3 时 PyAV 拒绝 metadata_errors](2026-12-20-faster-whisper-读取-mp3-时-pyav-拒绝-metadata_errors.md)：路径输入在解码阶段失败时，可用 FFmpeg 转成 16 kHz 单声道 float32 数组交给转写器。

- [Updream CLI 文本正文与参考音频回读](2026-12-20-updream-cli-文本正文与参考音频回读.md)：创建文本后核对正文，参考音频需分别核对模型、操作约束与任务回显。

- [MiniMax H3 FL2VA 尾帧与纵深运动冲突](2026-12-20-minimax-h3-fl2va-尾帧与纵深运动冲突.md)：首尾帧生成前先核对人物尺度与朝向，避免跑远后折返。

- [Qwen 换装任务中下半身先验解耦与 Inpaint 重绘实证](2026-11-01-naiwa-inpaint-prior-decoupling.md)：记录百褶裙下方人类修长大腿先验消除、遮罩解耦设计、双参考图引导下半身短粗双腿与深色小脚掌重绘的实证。

- [HiDream-O1 与 Qwen 图像编辑提示词与多主体解耦实证](2026-11-01-hidream-multiref-disentanglement.md)：记录双参考图直接混叠导致的角色并立与肢体异化、多模态注意力注意力机制冲突，以及单主体身份注入+精准文本驱动的终态验证。

- [ChatGPT 分享会话附件鉴权与 Firefox 登录态静默提取](2026-11-01-chatgpt-share-firefox-cookie-auth.md)：记录 ChatGPT 分享原图 401 鉴权机制、Edge 独占锁限制、Firefox 无感换取 AccessToken 流程与 Skill 沉淀。

- [ComfyUI Desktop 多环境混淆与 Hugging Face 镜像直连下载复盘](2026-11-01-comfy-desktop-env-and-hf-mirror-download.md)：记录客户端与运行区目录分工、引导器与核心虚拟环境区别、镜像直连与 `hf-xet` 缓冲机制沉淀。

- [Qwen 图片编辑工作流执行成功但提示词为空](2026-11-01-qwen-workflow-empty-prompt.md)：记录子图转换后关闭增强器分支丢失提示词的证据、修正和生成结果。

- [Windows TUN 开启时尝试实体网卡直连下载](2026-10-31-windows-tun-direct-download.md)：记录 DNS、源地址绑定、路由检查、镜像下载和证据边界。

- [Clash TUN 下 Antigravity 报告地区不支持](2026-10-31-clash-tun-antigravity-location.md)：记录 TUN 已接管、API 地区错误、查询站点 TLS 异常，以及切换美国家宽节点后的用户验证结果。

- [Windows 上可灵素材上传与命令提交](2026-10-31-kling-windows-cli-submission.md)：记录服务限流、带查询参数 URL 经 `.cmd` 解析失败，以及官方 PowerShell 入口的提交验证。

- [本地图片工作流的模型预检与直连下载](2026-10-31-comfy-local-image-bootstrap.md)：记录模型目录与权重文件的区别、无效参考图分支及直连下载的验证边界。

- [SDPose 提取动漫舞者动作时的腿部漏检](2026-10-31-sdpose-anime-leg-detection.md)：记录默认全图检测失败、主体框对照和前33帧动作修正的验证边界。

- [VACE 动作参考重生成时的原片外观混入](2026-10-31-vace-motion-reference-appearance-leak.md)：核对实际提交图、控制分支与输出帧，区分已证实设计缺口及待验证质量因素。

- [多人油画主体替换的人物对应偏差](2026-10-27-naiwa-multiple-subject-correspondence.md)：记录复杂遮挡下的对应问题与待验证的技能改进。
- [视频大笑关键帧的交叉步态](2026-10-28-video-keyframe-laugh-pose.md)：记录表情与站姿衔接问题及待验证的改进。

- [奶蛙改图的修改边界与表情迁移](2026-10-29-naiwa-edit-boundaries.md)：记录改造范围与表情基准混淆，以及通用规则改进。
- [Windows 上 B 站下载的浏览器登录态读取问题](2026-10-29-bilibili-windows-browser-cookies.md)：记录 Edge 读取失败与 Firefox 登录态下载验证。
- [内置生图服务因 COS 域名私网解析失败](2026-11-07-imagegen-cos-private-dns.md)：记录生图调用被私网地址防护拦截、影响全部调用类型的证据与待确认项。
- [B 站视频详情可查，UP 主投稿列表仍可能返回 HTTP 412](2026-12-22-bilibili-author-uploads.md) 记录请求失败步骤、批量查询间隔、受限时保留合集的方法和公开动态的取样边界。
