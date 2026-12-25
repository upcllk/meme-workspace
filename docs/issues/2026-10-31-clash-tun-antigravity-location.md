# Clash TUN 下 Antigravity 报告地区不支持

## 现象与影响

在 Windows 上启用 Clash Verge Rev 的 TUN、选择标注为“美国 02”的节点并使用全局模式后，Antigravity API 返回 `FAILED_PRECONDITION (code 400): User location is not supported for the API use.` 同时，多个公网 IP 查询站点的 HTTPS 请求在 Schannel TLS 握手阶段失败，容易被误判为 TUN 未接管或代理整体不可用。

## 调查证据

- TUN 虚拟网卡 `Mihomo` 处于 Up，IPv4 默认路由经 `198.18.0.2` 走 Mihomo；系统同时保留 WLAN 默认路由。Mihomo DNS 地址为 `198.18.0.2`，`ipinfo.io` 被解析为 Mihomo Fake-IP 网段 `198.18.0.x`。`netsh winhttp show proxy` 为直连，只说明 WinHTTP 未配置显式代理，不能据此判断 TUN 是否工作。
- 原“美国 02”节点下，`www.google.com/generate_204` 返回 HTTP 204，`https://antigravity.google` 返回 HTTP 200，说明普通 HTTPS 和官网首页可达。
- Clash Verge 服务日志记录 Antigravity 官网及 `daily-cloudcode-pa.googleapis.com`、`aicode.googleapis.com` 等 Antigravity API 相关主机使用 `GLOBAL`；连接详情显示 `GLOBAL / 美国 02`。没有证据表明这些请求绕过 Clash。
- Antigravity `language_server.log` 记录到 2026-10-31 19:33:55 的 API 400 地区不支持错误。错误本身来自 API 地区判定，不是官网连接失败或 TLS 错误。
- `api.ipify.org`、`ifconfig.me`、`checkip.amazonaws.com`、`icanhazip.com`、`ipinfo.io` 在测试时均发生 TLS 握手失败，即使连接日志显示走 `GLOBAL`。换到“美国 06（家宽）”后这些站点仍失败，因此不能把这些特定站点的 TLS 故障当作出口地区证据。
- 通过同一 TUN 路由访问 Cloudflare Trace 成功，返回 HTTP 200，显示 `colo=SJC`。精确出口 IP 未记入本记录。

## 处理与验证

1. 在 Clash Verge “代理”页保持全局模式，将活动节点从“美国 02”切换到“美国 06（家宽）”。
2. 通过 Cloudflare Trace 核实该节点请求从 SJC（美国圣何塞）接入；Google 和 Antigravity 官网仍可正常通过 HTTPS 访问。
3. 用户随后确认“可以了”，据此记录为用户观察到切换节点后 Antigravity 恢复。没有捕获到切换后 Antigravity API 的独立重试日志，因此不把“美国 02 的实际出口地区错误”写成已证明的唯一根因。

## 可复用排查步骤与遗留边界

- 先看默认路由、Mihomo 虚拟网卡、DNS Fake-IP，再看 Clash 连接/服务日志的目标主机与 `GLOBAL`/节点信息；不要用 WinHTTP 代理状态判断 TUN。
- 官网能打开只证明官网链路可达。地区错误要结合实际 API 域名及服务端返回判定；“美国”节点标签不是出口地区的独立证明。
- 若常见 IP 查询站点 TLS 握手失败，换不同服务验证。此次 Cloudflare Trace 可用，而数个其他查询站点不可用，说明单一查询端点失败不等于 TUN 故障。
- 本次可复用的恢复动作是切到“美国 06（家宽）”。节点提供商、出口 IP 归属及服务端地区识别机制未独立验证；如问题复发，先确认当前节点和 Cloudflare Trace，再在错误发生后立即检查 Antigravity API 相关连接及 `language_server.log`。
