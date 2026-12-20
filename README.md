# Mihomo for BoxProxy

国内直连、国外分流，支持 IPv4/IPv6、热点共享、地区自动选择、Apple、Google、AI、Telegram、FCM 与去广告。

## 配置文件说明

仓库提供两套模板，按你的 BoxProxy 使用方式二选一：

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

> 这是公开模板。如使用 `default_config.yaml`，请将 `在此填入订阅链接` 改为自己的 Clash/Mihomo 订阅链接；不要把私人订阅提交到公开仓库。

## 使用

1. 在 BoxProxy 中导入 `config.yaml`（配合订阅管理自动注入节点），或下载 `default_config.yaml` 填入订阅链接后导入。
2. 选择 **Mihomo + TProxy**，开启核心配置同步、TCP/UDP、DNS 接管；如网络支持，再开启 IPv6。
3. 更新订阅和规则后，在“国外代理”或各服务策略组中选择出口。

eBPF 的启用与热点流量接管由 BoxProxy 和设备内核决定，YAML 不单独开启它。热点共享时，请在 BoxProxy 选择实际热点接口（例如常见的 `wlan2`）。

## 策略与优化

- 美国、香港、日本、台湾、新加坡支持手动与隐藏自动选择；检测间隔 300 秒、容差 150 ms、按需测速（`lazy: true`）。
- Apple、Google、AI、Telegram、FCM 均可独立选出口；Apple 默认 `DIRECT`，FCM 默认跟随 `Google`。
- 远程规则集统一使用二进制 `.mrs` 格式，降低手机端内存占用与加载耗时。
- 去广告仅使用秋风官方“仅广告”规则，默认 `REJECT`。遇到误拦可在“去广告”改为 `PASS`。
- DNS 使用 `fake-ip` + DoH，并补全热点与常见连通性/STUN 过滤；国内域名直连国内 DNS，国外域名按策略组解析。

## 延迟测试

订阅健康检查和自动选择使用 `https://www.gstatic.com/generate_204`。BoxProxy 首页延迟目标建议分别使用：

| 名称 | 地址 | 分流 |
|---|---|---|
| Baidu | `https://www.baidu.com/` | DIRECT |
| Cloudflare | `https://cp.cloudflare.com/` | 国外代理 |
| Google | `https://www.google.com/generate_204` | Google |

## 参考

- [Mihomo 文档](https://wiki.metacubex.one/)
- [MetaCubeX 规则集](https://github.com/MetaCubeX/meta-rules-dat)
- [秋风广告规则](https://github.com/TG-Twilight/AWAvenue-Ads-Rule)
