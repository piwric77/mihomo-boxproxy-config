# Mihomo for BoxProxy

自用的 BoxProxy / Mihomo 配置：国内外分流、IPv4/IPv6、热点共享、地区自动选择、AI / Google（含 FCM）/ Apple / Telegram / 漏网之鱼独立分流，以及秋风去广告。

## 配置文件

按使用方式二选一：

| 文件 | 说明 | 链接 |
|---|---|---|
| `config.yaml` | 配合 BoxProxy 订阅管理自动注入节点（无需手填链接） | [查看](https://github.com/piwric77/mihomo-boxproxy-config/blob/main/config.yaml) · [Raw](https://raw.githubusercontent.com/piwric77/mihomo-boxproxy-config/main/config.yaml) |
| `default_config.yaml` | 独立模板，把 `在此填入订阅链接` 换成自己的订阅链接即可 | [查看](https://github.com/piwric77/mihomo-boxproxy-config/blob/main/default_config.yaml) · [Raw](https://raw.githubusercontent.com/piwric77/mihomo-boxproxy-config/main/default_config.yaml) |

`config.yaml` Raw：

```text
https://raw.githubusercontent.com/piwric77/mihomo-boxproxy-config/main/config.yaml
```

`default_config.yaml` Raw：

```text
https://raw.githubusercontent.com/piwric77/mihomo-boxproxy-config/main/default_config.yaml
```

## 使用

1. 在 BoxProxy 导入对应配置，选择 **Mihomo + TUN / TProxy**，打开核心配置同步、TCP/UDP 和 DNS 接管（有 IPv6 环境再开 IPv6）。
2. Android 系统“私人 DNS”请设为**关闭**或**自动**，配置会拦 853 端口，指定主机名会断网。
3. 更新订阅和规则后，在策略组里按需选出口。

热点共享请在 BoxProxy 里选实际热点网卡（常见为 `wlan2`）。

## 说明

- 远程规则全部用 `.mrs`，国内直连、国外走代理，未收录的小众域名按国内 IP 兜底，其余走 `漏网之鱼`（默认跟随 `国外代理`，可随时切直连）。
- 美、港、日、台、新支持手动和自动选线（300s / 150ms / `lazy: true` / 校验 `204`）。
- 各分流策略组只提供地区/自动/手动选择等分组选项，不在每个组里重复平铺单节点；需要指定单个节点时在 `手动选择` 或对应地区组内选即可。
- Apple（`apple-cn`）默认直连，AI 默认走美国，FCM 并入 `Google`。
- 去广告用秋风“仅广告”规则，默认 `REJECT`，误杀切 `PASS`。
- DNS 用 `fake-ip` + DoH，局域网、运营商 `3gppnetwork.org` 与 NTP / STUN / 连通性检测走直连；YAML 不写死 IPv6 开关，是否启用完全交由 BoxProxy 控制。

## 延迟测试

首页延迟检测可按以下目标填：

| 名称 | 地址 | 分流 |
|---|---|---|
| Baidu | `https://www.baidu.com/` | DIRECT |
| Cloudflare | `https://cp.cloudflare.com/` | 国外代理 |
| Google | `https://www.google.com/generate_204` | Google |

## 修改配置

两份配置由 [`scripts/generate_configs.py`](scripts/generate_configs.py) 生成，改动后运行一次即可同步：

```bash
python3 scripts/generate_configs.py
```

## 参考

- [Mihomo 文档](https://wiki.metacubex.one/)
- [MetaCubeX 规则集](https://github.com/MetaCubeX/meta-rules-dat)
- [秋风广告规则](https://github.com/TG-Twilight/AWAvenue-Ads-Rule)
