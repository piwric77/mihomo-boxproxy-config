# Mihomo for BoxProxy

国内直连、国外分流，支持 IPv4/IPv6、热点共享、地区自动选择、Apple、Google、AI、Telegram、FCM 与去广告。

## 配置文件说明

仓库提供两套模板，由 [`scripts/generate_configs.py`](scripts/generate_configs.py) 单源生成并保持同步，按你的 BoxProxy 使用方式二选一：

| 文件 | 适用场景 | 链接 |
|---|---|---|
| `config.yaml` | **BoxProxy 订阅管理自动注入节点**（无需手填订阅链接） | [查看](https://github.com/piwric77/mihomo-boxproxy-config/blob/main/config.yaml) · [Raw](https://raw.githubusercontent.com/piwric77/mihomo-boxproxy-config/main/config.yaml) |
| `default_config.yaml` | **独立模板**（需手动填写 `proxy-providers` 订阅链接） | [查看](https://github.com/piwric77/mihomo-boxproxy-config/blob/main/default_config.yaml) · [Raw](https://raw.githubusercontent.com/piwric77/mihomo-boxproxy-config/main/default_config.yaml) |

`config.yaml`（自动注入版）Raw 地址：

```text
https://raw.githubusercontent.com/piwric77/mihomo-boxproxy-config/main/config.yaml
```

`default_config.yaml`（手动填订阅版）Raw 地址：

```text
https://raw.githubusercontent.com/piwric77/mihomo-boxproxy-config/main/default_config.yaml
```

> 如使用 `default_config.yaml`，请将 `在此填入订阅链接` 改为自己的 Clash/Mihomo 订阅链接。

## 使用

1. 在 BoxProxy 中导入 `config.yaml`（配合订阅管理自动注入节点），或下载 `default_config.yaml` 填入订阅链接后导入。
2. 选择 **Mihomo + TProxy**，开启核心配置同步、TCP/UDP、DNS 接管；如网络支持，再开启 IPv6。
3. **Android 私人 DNS**：请将系统“私人 DNS”设为**关闭**或**自动**（配置中会拦截 `853` 端口以防止 DoT/DoQ 绕过 DNS 接管；若设为“指定主机名”会导致断网）。
4. 更新订阅和规则后，在“国外代理”或各服务策略组中选择出口。

eBPF 的启用与热点流量接管由 BoxProxy 和设备内核决定，YAML 不单独开启它。热点共享时，请在 BoxProxy 选择实际热点接口（例如常见的 `wlan2`）。

## 策略与优化

- **自动选线与健康检查**：美国、香港、日本、台湾、新加坡支持手动与隐藏自动选择；检测间隔 300 秒、容差 150 ms、按需测速（`lazy: true`），并启用 `expected-status: 204` 避免误选返回 403/502/302 的异常节点；地区正则覆盖 `HKT`、`HKBN`、`HGC`、`Hinet`、`SoftBank`、`IIJ` 及常见城市/BGP 命名。
- **AI 独立自动选线**：`AI` 策略组默认使用隐藏的 `AI-自动选择`（自动排除香港节点与信息节点），避免默认走延迟最低的香港出口导致 OpenAI / Claude / Gemini 地区受限；`FCM`、`AI`、`Telegram` 支持直接选择单节点，便于独立指定落地。
- **精准国内外分流**：`cn_domain` 直连 + `geolocation-!cn` 优先走代理 + `cn_ip`（解析兜底）直连，既减少常见国外域名的本地 DNS 耗时，也避免未收录进 `geosite:cn` 的小众国内站点误绕代理。
- **Apple 分流**：改用官方 `apple-cn.mrs` 覆盖国内 CDN、App Store 与 iCloud CN，默认 `DIRECT`（可在 `Apple` 组随时切代理），同时让 Apple Intelligence、Apple TV+ 等海外服务自然走代理。
- **规则集与移动端优化**：远程规则集统一使用二进制 `.mrs` 格式；`log-level: warning` 降低常驻日志 I/O；`keep-alive-idle/interval: 15` 提升蜂窝网下 FCM/Telegram 长连接稳定性；`lan-allowed-ips` 限制 `allow-lan` 仅对私网/热点网段开放（如在公共 Wi-Fi 使用本地代理端口，建议额外配置 `authentication`）。
- **去广告**：使用秋风官方“仅广告”规则，默认 `REJECT`。遇到误拦可在“去广告”改为 `PASS`。
- **DNS 与嗅探**：
  - 使用 `fake-ip` + DoH；局域网/热点域名走 `system` DNS，NTP、连通性检测与 STUN 域名走国内直连 DoH，避免误走代理 DNS。
  - `sniffer` 开启 `override-destination: true` 并配置 `Mijia Cloud`、`+.push.apple.com` 跳过列表，解决热点设备开启 DoH 或缓存污染 IP 时的连接异常。
  - **IPv6 说明**：未配置 `fake-ip-range6`，入站 Fake-IP 仅下发 IPv4（避免部分 BoxProxy `ip6tables` 规则绕过 `fc00::/7` ULA 网段），出站方向仍完整支持 IPv6。

## 延迟测试

订阅健康检查和自动选择使用 `https://www.gstatic.com/generate_204`（期望状态码 `204`）。BoxProxy 首页延迟目标建议分别使用：

| 名称 | 地址 | 分流 |
|---|---|---|
| Baidu | `https://www.baidu.com/` | DIRECT |
| Cloudflare | `https://cp.cloudflare.com/` | 国外代理 |
| Google | `https://www.google.com/generate_204` | Google |

## 维护与校验

修改配置请编辑 [`scripts/generate_configs.py`](scripts/generate_configs.py) 后运行：

```bash
python3 scripts/generate_configs.py
```

仓库配置了 GitHub Actions（[`.github/workflows/validate.yml`](.github/workflows/validate.yml)），每次推送和 PR 会自动校验：
1. `config.yaml` 与 `default_config.yaml` 与生成脚本完全同步；
2. 地区与信息节点过滤正则的匹配测试；
3. 所有远程 `.mrs` 规则集链接可正常下载；
4. 使用官方 Mihomo 核心执行 `mihomo -t` 校验两套配置。

## 参考

- [Mihomo 文档](https://wiki.metacubex.one/)
- [MetaCubeX 规则集](https://github.com/MetaCubeX/meta-rules-dat)
- [秋风广告规则](https://github.com/TG-Twilight/AWAvenue-Ads-Rule)
