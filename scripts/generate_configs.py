#!/usr/bin/env python3
"""Generate config.yaml and default_config.yaml from a single source of truth."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent

EXCLUDE_INFO_INNER = (
    r"剩余|到期|过期|流量|订阅|官网|网址|导航|失联|客服|套餐|公告|重置|"
    r"返利|邀请|群组|频道|邮箱|维护|通知|说明|traffic|expire|website|reset|renew"
)

REGION_FILTERS = {
    "us": (
        r"🇺🇸|美国|美國|洛杉矶|洛杉磯|纽约|紐約|西雅图|西雅圖|圣何塞|旧金山|舊金山|"
        r"硅谷|芝加哥|达拉斯|凤凰城|俄勒冈|弗吉尼亚|"
        r"(^|[^a-z])(usa?|usbgp)([^a-z]|$)|"
        r"united\s*states|america|los\s*angeles|san\s*jose|seattle|new\s*york|"
        r"chicago|dallas|silicon\s*valley|phoenix|oregon|ashburn"
    ),
    "hk": r"🇭🇰|香港|(^|[^a-z])(hkg?|hkt|hkbn|hgc|wtt|hkbgp)([^a-z]|$)|hong\s*kong",
    "jp": (
        r"🇯🇵|日本|东京|東京|大阪|埼玉|横滨|橫濱|"
        r"(^|[^a-z])(jpn?|iij|bbtec|jpbgp|jpiij)([^a-z]|$)|japan|tokyo|osaka|softbank"
    ),
    "tw": (
        r"🇹🇼|台湾|台灣|臺灣|台北|臺北|高雄|台中|臺中|彰化|"
        r"(^|[^a-z])(twn?|twbgp)([^a-z]|$)|taiwan|taipei|hinet"
    ),
    "sg": r"🇸🇬|新加坡|狮城|獅城|坡县|坡縣|(^|[^a-z])(sgp?|sgbgp)([^a-z]|$)|singapore",
}


def wrap_regex(inner: str) -> str:
    return f"'(?i)({inner})'"


def render_config(mode: str) -> str:
    if mode not in ("boxproxy", "standalone"):
        raise ValueError(f"Unsupported mode: {mode}")

    is_boxproxy = mode == "boxproxy"
    header = (
        "# BoxProxy / Mihomo：国内外分流、IPv6、热点共享（适配订阅管理自动注入）"
        if is_boxproxy
        else "# BoxProxy / Mihomo：国内外分流、IPv6、热点共享（手动填写订阅链接版）"
    )

    if is_boxproxy:
        select_base = """  select_base: &select_base
    type: select
    include-all: true
    exclude-type: 'dns'
    exclude-filter: *exclude_info"""

        auto_base = """  auto_base: &auto_base
    icon: 'https://fastly.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Auto.png'
    hidden: true
    type: url-test
    include-all: true
    exclude-type: 'dns'
    exclude-filter: *exclude_info
    url: 'https://www.gstatic.com/generate_204'
    expected-status: 204
    interval: 300
    timeout: 5000
    tolerance: 150
    lazy: true
    empty-fallback: REJECT"""

        proxy_providers_block = ""

        other_exclude_inner = "|".join(
            [EXCLUDE_INFO_INNER, *REGION_FILTERS.values()]
        )
        other_group = f"""  - name: '其他节点'
    icon: 'https://fastly.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/World_Map.png'
    type: select
    include-all: true
    exclude-type: 'dns'
    exclude-filter: {wrap_regex(other_exclude_inner)}
    empty-fallback: REJECT"""

        ai_exclude_inner = "|".join([EXCLUDE_INFO_INNER, REGION_FILTERS["hk"]])
        ai_auto_exclude = wrap_regex(ai_exclude_inner)
    else:
        select_base = """  select_base: &select_base
    type: select
    use: ['机场订阅']"""

        auto_base = """  auto_base: &auto_base
    icon: 'https://fastly.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Auto.png'
    hidden: true
    type: url-test
    use: ['机场订阅']
    url: 'https://www.gstatic.com/generate_204'
    expected-status: 204
    interval: 300
    timeout: 5000
    tolerance: 150
    lazy: true
    empty-fallback: REJECT"""

        proxy_providers_block = """
proxy-providers:
  机场订阅:
    type: http
    url: '在此填入订阅链接'
    exclude-filter: *exclude_info
    path: ./proxy_provider/my_subscription.yaml
    interval: 86400
    proxy: DIRECT
    health-check:
      enable: true
      url: https://www.gstatic.com/generate_204
      expected-status: 204
      interval: 300
      timeout: 5000
      lazy: true
"""

        other_exclude_inner = "|".join(REGION_FILTERS.values())
        other_group = f"""  - name: '其他节点'
    icon: 'https://fastly.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/World_Map.png'
    <<: *select_base
    exclude-filter: {wrap_regex(other_exclude_inner)}
    empty-fallback: REJECT"""

        ai_auto_exclude = "*filter_hk"

    return f"""{header}
# 由 scripts/generate_configs.py 自动生成，请勿仅手工修改单份配置。

_anchors:
  exclude_info: &exclude_info {wrap_regex(EXCLUDE_INFO_INNER)}
  filter_us: &filter_us {wrap_regex(REGION_FILTERS["us"])}
  filter_hk: &filter_hk {wrap_regex(REGION_FILTERS["hk"])}
  filter_jp: &filter_jp {wrap_regex(REGION_FILTERS["jp"])}
  filter_tw: &filter_tw {wrap_regex(REGION_FILTERS["tw"])}
  filter_sg: &filter_sg {wrap_regex(REGION_FILTERS["sg"])}

  cn_dns: &cn_dns
    - https://223.5.5.5/dns-query#DIRECT
    - https://1.12.12.12/dns-query#DIRECT

{select_base}

{auto_base}

  mrs_domain: &mrs_domain
    type: http
    behavior: domain
    format: mrs
    interval: 86400
    proxy: 国外代理

  mrs_ipcidr: &mrs_ipcidr
    type: http
    behavior: ipcidr
    format: mrs
    interval: 86400
    proxy: 国外代理
{proxy_providers_block}
mixed-port: 7890
redir-port: 9797
tproxy-port: 9898
allow-lan: true
bind-address: '*'
lan-allowed-ips:
  - 127.0.0.0/8
  - 10.0.0.0/8
  - 100.64.0.0/10
  - 172.16.0.0/12
  - 192.168.0.0/16
  - ::1/128
  - fc00::/7
  - fe80::/10
mode: rule
log-level: warning
ipv6: true
tcp-concurrent: true
unified-delay: true
keep-alive-idle: 15
keep-alive-interval: 15
find-process-mode: off
external-controller: 127.0.0.1:9090
external-ui: ./dashboard

profile:
  store-selected: true
  store-fake-ip: true

tun:
  enable: false

sniffer:
  enable: true
  force-dns-mapping: true
  parse-pure-ip: true
  override-destination: true
  sniff:
    HTTP:
      ports: [80, 8080-8880]
    TLS:
      ports: [443, 8443]
    QUIC:
      ports: [443, 8443]
  skip-domain:
    - '+.lan'
    - '+.local'
    - 'Mijia Cloud'
    - '+.push.apple.com'

dns:
  enable: true
  cache-algorithm: arc
  prefer-h3: false
  respect-rules: false
  listen: '[::]:1053'
  ipv6: true
  enhanced-mode: fake-ip
  # 未配置 fake-ip-range6：入站 Fake-IP 仅下发 IPv4（避免部分 BoxProxy ip6tables 绕过 fc00::/7），出站仍支持 IPv6
  fake-ip-range: 198.18.0.1/16
  fake-ip-filter:
    - '+.lan'
    - '+.local'
    - '+.arpa'
    - '+.home.arpa'
    - 'localhost'
    - '+.mshome.net'
    - '+.ntp.org'
    - '+.pool.ntp.org'
    - 'time.*.com'
    - 'time.*.gov'
    - 'time.*.apple.com'
    - 'ntp.*.com'
    - '+.msftconnecttest.com'
    - '+.msftncsi.com'
    - 'captive.apple.com'
    - 'connectivitycheck.gstatic.com'
    - 'connectivitycheck.platform.hicloud.com'
    - '+.stun.*.*'
    - '+.stun.*.*.*'
    - '+.stun.*.*.*.*'
  default-nameserver:
    - 223.5.5.5
    - 1.12.12.12
  proxy-server-nameserver: *cn_dns
  direct-nameserver: *cn_dns
  nameserver-policy:
    '+.lan,+.local,+.arpa,+.home.arpa,+.mshome.net':
      - system
    '+.ntp.org,+.pool.ntp.org,time.*.com,time.*.gov,time.*.apple.com,ntp.*.com,+.msftconnecttest.com,+.msftncsi.com,captive.apple.com,connectivitycheck.platform.hicloud.com,+.stun.*.*,+.stun.*.*.*,+.stun.*.*.*.*': *cn_dns
    'rule-set:apple_cn_domain,cn_domain': *cn_dns
  nameserver:
    - 'https://1.1.1.1/dns-query#国外代理'
    - 'https://8.8.8.8/dns-query#国外代理'

proxies:
  - name: DNS_Hijack
    type: dns

proxy-groups:
  - name: '国外代理'
    icon: 'https://fastly.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Proxy.png'
    type: select
    proxies: ['自动选择', '美国', '香港', '日本', '台湾', '新加坡', '其他节点', '手动选择']

  - name: 'Apple'
    icon: 'https://fastly.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Apple.png'
    type: select
    proxies: ['DIRECT', '国外代理', '自动选择', '美国', '香港', '日本', '台湾', '新加坡', '其他节点', '手动选择']

  - name: 'Google'
    icon: 'https://fastly.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Google_Search.png'
    type: select
    proxies: ['国外代理', '自动选择', '美国', '香港', '日本', '台湾', '新加坡', '其他节点', '手动选择']

  - name: 'FCM'
    icon: 'https://fastly.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Google.png'
    <<: *select_base
    proxies: ['Google', '国外代理', 'DIRECT', '美国', '香港', '日本', '台湾', '新加坡']

  - name: 'AI'
    icon: 'https://fastly.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/ChatGPT.png'
    <<: *select_base
    proxies: ['AI-自动选择', '美国', '日本', '新加坡', '台湾', '国外代理', '香港']

  - name: 'Telegram'
    icon: 'https://fastly.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Telegram.png'
    <<: *select_base
    proxies: ['国外代理', '美国', '日本', '新加坡', '台湾', '香港']

  - name: '去广告'
    icon: 'https://fastly.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/AdBlack.png'
    type: select
    proxies: [REJECT, REJECT-DROP, PASS]

  - name: '美国'
    icon: 'https://fastly.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/United_States.png'
    <<: *select_base
    proxies: ['美国-自动选择']
    filter: *filter_us

  - name: '香港'
    icon: 'https://fastly.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Hong_Kong.png'
    <<: *select_base
    proxies: ['香港-自动选择']
    filter: *filter_hk

  - name: '日本'
    icon: 'https://fastly.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Japan.png'
    <<: *select_base
    proxies: ['日本-自动选择']
    filter: *filter_jp

  - name: '台湾'
    icon: 'https://fastly.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Taiwan.png'
    <<: *select_base
    proxies: ['台湾-自动选择']
    filter: *filter_tw

  - name: '新加坡'
    icon: 'https://fastly.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Singapore.png'
    <<: *select_base
    proxies: ['新加坡-自动选择']
    filter: *filter_sg

  - name: '手动选择'
    icon: 'https://fastly.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Static.png'
    <<: *select_base
    empty-fallback: REJECT

{other_group}

  - name: '自动选择'
    <<: *auto_base

  - name: 'AI-自动选择'
    <<: *auto_base
    exclude-filter: {ai_auto_exclude}

  - name: '美国-自动选择'
    <<: *auto_base
    filter: *filter_us

  - name: '香港-自动选择'
    <<: *auto_base
    filter: *filter_hk

  - name: '日本-自动选择'
    <<: *auto_base
    filter: *filter_jp

  - name: '台湾-自动选择'
    <<: *auto_base
    filter: *filter_tw

  - name: '新加坡-自动选择'
    <<: *auto_base
    filter: *filter_sg

rule-providers:
  fcm_domain:
    type: inline
    behavior: domain
    payload:
      - 'mtalk.google.com'
      - 'mtalk4.google.com'
      - 'mtalk-staging.google.com'
      - 'mtalk-dev.google.com'
      - 'alt1-mtalk.google.com'
      - 'alt2-mtalk.google.com'
      - 'alt3-mtalk.google.com'
      - 'alt4-mtalk.google.com'
      - 'alt5-mtalk.google.com'
      - 'alt6-mtalk.google.com'
      - 'alt7-mtalk.google.com'
      - 'alt8-mtalk.google.com'
      - 'android.apis.google.com'
      - 'device-provisioning.googleapis.com'
      - 'firebaseinstallations.googleapis.com'
      - 'fcm.googleapis.com'
      - 'fcmregistrations.googleapis.com'
      - 'iid.googleapis.com'
      - 'android.clients.google.com'
  awa_ads:
    <<: *mrs_domain
    url: 'https://raw.githubusercontent.com/TG-Twilight/AWAvenue-Ads-Rule/main/Filters/AWAvenue-Ads-Rule-Clash-Only.Ads.mrs'
    path: ./rule_provider/awavenue-ads-only.mrs
  apple_cn_domain:
    <<: *mrs_domain
    url: 'https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/apple-cn.mrs'
    path: ./rule_provider/apple_cn_domain.mrs
  ai_domain:
    <<: *mrs_domain
    url: 'https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/category-ai-!cn.mrs'
    path: ./rule_provider/ai_domain.mrs
  tg_domain:
    <<: *mrs_domain
    url: 'https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/telegram.mrs'
    path: ./rule_provider/tg_domain.mrs
  tg_ip:
    <<: *mrs_ipcidr
    url: 'https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geoip/telegram.mrs'
    path: ./rule_provider/tg_ip.mrs
  google_domain:
    <<: *mrs_domain
    url: 'https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/google.mrs'
    path: ./rule_provider/google_domain.mrs
  cn_domain:
    <<: *mrs_domain
    url: 'https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/cn.mrs'
    path: ./rule_provider/cn_domain.mrs
  geolocation_not_cn:
    <<: *mrs_domain
    url: 'https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/geolocation-!cn.mrs'
    path: ./rule_provider/geolocation_not_cn.mrs
  cn_ip:
    <<: *mrs_ipcidr
    url: 'https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geoip/cn.mrs'
    path: ./rule_provider/cn_ip.mrs

rules:
  - DST-PORT,53,DNS_Hijack
  - DST-PORT,853,REJECT
  - DOMAIN-SUFFIX,lan,DIRECT
  - DOMAIN-SUFFIX,local,DIRECT
  - DOMAIN,localhost,DIRECT
  - IP-CIDR,0.0.0.0/8,DIRECT,no-resolve
  - IP-CIDR,10.0.0.0/8,DIRECT,no-resolve
  - IP-CIDR,100.64.0.0/10,DIRECT,no-resolve
  - IP-CIDR,127.0.0.0/8,DIRECT,no-resolve
  - IP-CIDR,169.254.0.0/16,DIRECT,no-resolve
  - IP-CIDR,172.16.0.0/12,DIRECT,no-resolve
  - IP-CIDR,192.168.0.0/16,DIRECT,no-resolve
  - IP-CIDR,224.0.0.0/4,DIRECT,no-resolve
  - IP-CIDR6,::1/128,DIRECT,no-resolve
  - IP-CIDR6,fc00::/7,DIRECT,no-resolve
  - IP-CIDR6,fe80::/10,DIRECT,no-resolve
  - IP-CIDR6,ff00::/8,DIRECT,no-resolve
  - RULE-SET,awa_ads,去广告
  - RULE-SET,fcm_domain,FCM
  - RULE-SET,apple_cn_domain,Apple
  - AND,((NETWORK,UDP),(DST-PORT,443),(RULE-SET,google_domain)),REJECT
  - RULE-SET,ai_domain,AI
  - RULE-SET,tg_domain,Telegram
  - RULE-SET,tg_ip,Telegram,no-resolve
  - RULE-SET,google_domain,Google
  - RULE-SET,cn_domain,DIRECT
  - RULE-SET,geolocation_not_cn,国外代理
  - RULE-SET,cn_ip,DIRECT
  - MATCH,国外代理
"""


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate or verify config.yaml and default_config.yaml."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check whether generated files match existing files without writing.",
    )
    args = parser.parse_args()

    targets = {
        ROOT / "config.yaml": render_config("boxproxy"),
        ROOT / "default_config.yaml": render_config("standalone"),
    }

    if args.check:
        out_of_sync = []
        for path, expected in targets.items():
            actual = path.read_text(encoding="utf-8") if path.exists() else None
            if actual != expected:
                out_of_sync.append(path.name)
        if out_of_sync:
            print(
                "Out of sync with scripts/generate_configs.py: "
                + ", ".join(out_of_sync),
                file=sys.stderr,
            )
            return 1
        print("All config files are in sync with scripts/generate_configs.py.")
        return 0

    for path, content in targets.items():
        path.write_text(content, encoding="utf-8", newline="\n")
        print(f"Wrote {path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
