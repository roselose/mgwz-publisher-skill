---
name: mgwz-publisher
description: 把美股上市公司基本资料按固定格式逐篇发布到 WordPress 站点（mgwz.com 美股上市公司大全的实跑流程）。当任务是按股票代码队列为上市公司建草稿、核对、发布并记账，或维护这类站点的队列/冷却/核对纪律、合并退市更名跟进、财报补丁时使用。工人只建草稿，主代理独立核对后发布；每轮一篇、五分钟冷却。
---

# mgwz-publisher：美股上市公司大全发布

按股票代码 A–Z 队列，把美股上市公司基本资料以统一格式发布到 WordPress 站点。
本 skill 只含流程与规则；运行数据（队列、档案、总表、研究记录）放在独立数据目录，
凭证只经环境变量注入，绝不写入任何文件或仓库。

## 先读什么

每轮只读三样，不要多读：

1. 数据目录 `data/STATE.md`——队列状态（下一篇代码、上篇发布时间、待核对草稿、计数）。
2. `references/RULES.md`——全部发文规则，唯一规则源。规则变更只改它。
3. 总表对应行——只读 STATE.md 指针指向的那一行，不读全表。

禁止读：`data/RECORD.md` 全文（档案库，仅主代理定点读写）、长期记忆文件、
往期 dated log、其他公司的 work 目录、`data/PATCH_QUEUE.md` 全文
（追加前只 `grep <代码>` 查重复）。

执行纪律（核对、冷却 gate、工人边界、封面目视、链接冲突）见
`references/guardrails.md`，与 RULES.md 配套，两处不重复。

## 配置（换站点改这里，不改规则）

站点相关值抽到配置，下列为 mgwz.com 示例默认配置：

| 配置项 | mgwz 示例值 | 说明 |
|---|---|---|
| 站点地址 | `https://www.mgwz.com` | 环境变量 `WP_SITE_URL` |
| 文章分类 | 美股大全，ID 1 | payload `categories=[1]` |
| 固定链接 | `/<代码小写>.html` | 点号代码用连字符小写，如 `bf-b` |
| 标普500标签 | ID 199，slug `sp500` | 逐篇按当期英文维基名单复核 |
| 纳斯达克100标签 | ID 200，slug `nasdaq100` | 同上 |
| 加密货币囤币标签 | ID 1283，slug `crypto-treasury` | 须有公开披露证据 |
| 新云公司标签 | ID 1284，slug `neocloud` | 须有公开业务证据 |
| SEC User-Agent | `Mgwz Research research@mgwz.com` | 换成自己的联系邮箱 |
| 冷却 | 300 秒 | 锚定 live 最新已发布文章的 `modified_gmt` |
| 调度示例 | 每 5 分钟一轮；每周五 16:30 America/New_York 合并核查 | 可替换为任意调度器 |

凭证环境变量见 `config.example.env`：`WP_SITE_URL`、`WP_USERNAME`、
`WP_APP_PASSWORD`（WordPress 应用程序密码，HTTP Basic）。
真实值只放 `.env`（已 gitignore）或密钥管理器，绝不提交。

## 流程骨架

1. **防重复锁**：读 STATE.md。“进行中”标记在 40 分钟内则本轮静默结束；
   只有“待核对”标记则跳过该代码、取指针下一篇。开工写
   “进行中：<代码> <UTC时间>”；交稿改“待核对：<代码> <UTC时间> + post ID”。
   动手前先打开 `https://<站点>/<代码小写>.html`，已存在则跳过、指针下移，
   绝不重复发布。
2. **排除复核**（RULES.md 第 12 节）：ETF、共同基金、SPAC、权证、单位、
   优先股、Shell Companies、封闭式基金——跳过并记入 STATE.md 跳过简表。
3. **取材**：Yahoo Finance profile 优先，打不开用 Wikipedia + SEC 备案兜底；
   产品服务取官网 About/Products/IR + Wikipedia + Yahoo；CIK 取总表 cik 列。
   浏览器步骤遇审批等待视为该来源不可用，改用 Wikipedia/Yahoo/SEC/Wikimedia，
   不停下等审批。
4. **建草稿（工人）**：按 RULES.md 写正文（标题、P0、封面、P1、产品段、P3、
   历史、投资段、参考资料、标签）；封面 logo 三处查（Wikimedia Commons、
   英文维基信息框、公司官网），真正透明底、无衬底，背景为写实生成场景，
   1024×768 WebP、≤120KB 为佳，合成后目视核对。
   组装：`scripts/wp.py upload-media` → `search-tag`（缺失 `create-tag`；
   中文名标签 slug=代码小写，英文名标签去逗号）→ 正文 `__COVER_URL__`
   占位替换为真实 source_url → JSON（slug=代码小写、status=draft、
   categories、tags、featured_media）→ `create-post` → `get-post` 核对。
   工作目录 `data/work-<代码小写>/` 放 RESEARCH.md、WORKLOG.md、SEC 原文、
   封面、`<代码小写>-post.json`。PATCH_QUEUE.md 追加前先 grep 查重复。
5. **核对与发布（主代理）**：不采信工人报数，逐项实测（字数含空格 len()、
   标签按 ID 核对、封面亲自看、live `content.raw` 核对、占位符为 0）。
   冷却 gate 与发布在同一脚本/命令链内，gate 失败即停；发布 payload
   status 显式 `publish`。发布后前台核对标题、封面、三个 H2。
   真实固定链接冲突只建后缀 slug 草稿、通知站长手动发布，不自行发布。
6. **记账**：RECORD.md 前置发布记录（字符串拼接，不按行号切片）；
   更新 STATE.md（上一篇发布、计数、指针——指针读总表实际下一行，不按字母猜）；
   dated log 追加本轮条目；PATCH_QUEUE 条目 grep 核实。
7. **跟进**：待决合并/收购/私有化/更名按 RULES.md 第 18 节登记
   MERGER_TRACKING.md，每周五核查（无变化静默，有变化更新文章并通知）；
   财报补丁按 PATCH_QUEUE 在新财报后复核 P3 与雇员数；
   退市风险直接在 P0 末加披露句，不询问。

## 节奏与汇报

- 每轮最多发布一篇；五分钟冷却为硬规则，速度不降核对质量。
- 目标每小时 3–4 篇：工人交稿后下一轮立即开始下一篇草稿，
  主代理同时核对上一篇，两者并行。
- 常规成功静默；失败、超时跳过、整表发完才通知。
- 需用户确认的选择题（退市披露与第 18 节情形除外）30 分钟无确认按“跳过”
  处理并通知后续选项，迟复仍可执行。

## 模板

`templates/` 下有 STATE.md、RECORD.md、PATCH_QUEUE.md、MERGER_TRACKING.md
空模板，复制到数据目录后使用。数据目录建议单独建私有仓库；
SEC 备案原文与图片体量大，不入 git，本地归档。
