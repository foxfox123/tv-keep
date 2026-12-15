# 影视仓订阅 · 修复版（fish2035/xs 体系）

基于 `https://3092.kstore.space/api.json` 修复。原配置打开首页一直转圈，原因不在壳、
不在网络、也不在下载：**站点列表第一位的 `csp_Nostr` 在配套 `spider.jar` 里根本没有
这个类**，而影视仓 6.2.5 是同步初始化站点，抓不到类就一直卡住。

## 订阅地址

推荐（国内直连，提交后即时生效）：

```
https://gh-proxy.com/https://raw.githubusercontent.com/foxfox123/tv-keep/xs/api.json
```

备用：

```
https://ghfast.top/https://raw.githubusercontent.com/foxfox123/tv-keep/xs/api.json
https://cdn.jsdelivr.net/gh/foxfox123/tv-keep@xs/api.json
https://raw.githubusercontent.com/foxfox123/tv-keep/xs/api.json
```

> jsdelivr 走 CDN 缓存，更新可能延迟几小时；前两个走 raw，推送后立刻生效。
> 影视仓「设置 → 配置地址」粘贴上述任一地址即可，盒子端不用做别的改动。

## 修了什么

只删掉了 `Nostr推荐` 这一个站点，其余 126 个站点、jar 地址、解析、规则、DoH、
播放器参数等**全部原样保留**。

| 检查项 | 原配置 | 修复版 |
|---|---|---|
| 站点数 | 127 | 126 |
| 首位站点 | Nostr推荐 (`csp_Nostr`) | 豆瓣 • 首页 (`csp_Douban`, `indexs:1`) |
| `csp_` 引用 / 去重类名 | 119 / 81 | 118 / 80 |
| jar 内爬虫主类 | 113 | 113 |
| **缺失类** | **1（`Nostr`）** | **0** |

校验方式：解析 `spider.jar` 内 `classes.dex` 的 `type_ids`，取出
`com/github/catvod/spider/` 包下 113 个主类，与配置里所有 `csp_XXX` 求交集。
原配置 81 个类名中 80 个命中、仅 `Nostr` 缺失；修复版 80/80 全命中。
`dex` 全部字符串/类型里 "Nostr" 出现 0 次。

顺带确认首页不会落空：新的首位「豆瓣 • 首页」带 `indexs: 1`，本身就是首页型站点。

## 自检

作者以后若更新 jar，或你想换另一份配置，跑一次覆盖率检查即可提前发现同类问题：

```
python check.py api.json spider.jar
```

输出 `OK: 所有 csp_ 引用 100% 命中` 才安全；列出「缺失类」就说明会重演转圈。

## jar 灾备

`spider.jar` 是本分支锁定备份：`2,044,180` 字节，md5 `74d2bc9c086c0e87eba3e1b17560a55f`，
与盒子已缓存的 jar 完全一致。

**配置里的 `spider` 字段刻意保持原 `cnb.cool` 地址不变** —— 该源国内可直连、
已实测下载成功，贸然改成 GitHub raw 反而可能让盒子下不到 jar、导致 118 个站点全挂。

只有当日后发现作者误换了不配套的 jar 时，才把 `api.json` 的 `spider` 改成：

```
https://gh-proxy.com/https://raw.githubusercontent.com/foxfox123/tv-keep/xs/spider.jar
```

改完记得重跑 `check.py` 复核覆盖率。

## 首页分类标签（猜你喜欢 / 热门电影 / 热播剧集…）不显示？

这是**应用私有目录缺失文件**，与 `api.json` 无关。豆瓣爬虫的 `Douban.homeContent()`
会读取 `files/Pizazz/config.json` 里的 `homePage` 来生成首页标签；ewm（5.0.13 分支）
等新装应用该目录为空，解析抛出 `JSONException: End of input at character 0`，
首页就只剩一个「主页」按钮、没有分类标签。

修复：把下面内容存为 `config.json`（595 字节），放到
`/data/data/<应用包名>/files/Pizazz/config.json`，属主改成该应用 uid 后重启应用：

```json
{"version":"32.0","update":"关闭","danmuColor":"默认","aliQuality":"阿里原画","quarkQuality":"夸克原画","ucQuality":"UC无限","baiduQuality":"百度原画","123Quality":"123无限","panBlock":"","proxyMode":"Go多线程","pansouUrl":"https://so.252035.xyz","panView":"文件夹视图","panOrder":"百度,夸克,UC,迅雷,光鸭,天翼,123,阿里,移动","homePage":"猜你喜欢,热门电影,热播剧集,热门动漫,热播综艺,电影筛选,电视筛选,电影榜单,电视剧榜单","aliThread":"64","quarkThread":"16","ucThread":"自动","baiduThread":"10","xunleiThread":"10"}
```

adb（root）示例，包名按实际应用替换：

```
adb shell "su 0 mkdir -p /data/data/com.lxhfans.tvbox0.ewm/files/Pizazz"
adb push config.json /sdcard/config.json
adb shell "su 0 cp /sdcard/config.json /data/data/com.lxhfans.tvbox0.ewm/files/Pizazz/config.json"
adb shell "su 0 chown u0_a58:u0_a58 /data/data/com.lxhfans.tvbox0.ewm/files/Pizazz/config.json"
adb shell "su 0 chmod 666 /data/data/com.lxhfans.tvbox0.ewm/files/Pizazz/config.json"
```

说明：5.0.18 / 6.2.5 应用自己通常已带该文件。6.2.5 的首页是「主页 + 首页数据源」
布局，本身不会把豆瓣九个分类标签排到顶部，但豆瓣热播墙正常；分类标签只在
5.0.13/5.0.18 这类分支上显示。

## 与 config 分支的区别

- `config` 分支：每日 10:10 自动体检发布的**纯 HTTP API 自包含配置**（25 采集站 +
  179 频道位），不依赖任何 jar，由 `tools/daily.py` 维护。
- 本 `xs` 分支：原 xs 体系（jar + 126 个 `csp_` 站点）的修复版，**静态快照，无定时任务**。

两分支互不干扰。若想彻底摆脱 jar 依赖，直接用 `config` 分支的订阅地址更省事。
