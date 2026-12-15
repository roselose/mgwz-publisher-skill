# mgwz-publisher skill

把美股上市公司基本资料按固定格式逐篇发布到 WordPress 站点的 agent skill，
源自 www.mgwz.com「美股上市公司大全」的实跑流程（总表 4817 行、已发布 4220 篇）。

## 结构

- `SKILL.md`——触发场景、配置、流程骨架、节奏与汇报。
- `references/RULES.md`——发文规则唯一来源（标题/中文名、正文结构、P3 财务、
  封面、标签、退市披露、合并退市更名第 18 节等）。
- `references/guardrails.md`——执行纪律（只读必要文件、工人只建草稿、
  主代理独立核对、五分钟冷却 gate、content.raw 核对、链接冲突处理）。
- `scripts/wp.py`——WordPress REST 发布脚本（upload-media、search-tag、
  create-tag、create-post、get-post、update-post、get-media、delete-media、me）。
- `templates/`——STATE.md、RECORD.md、PATCH_QUEUE.md、MERGER_TRACKING.md 空模板。
- `config.example.env`——环境变量占位符示例。

## 依赖

- Python 3（仅标准库）。
- WordPress 站点 + 应用程序密码（Users → Profile → Application Passwords），
  经环境变量 `WP_SITE_URL` / `WP_USERNAME` / `WP_APP_PASSWORD` 注入。
- 图片生成工具（封面背景写实场景）与 logo 来源
  （Wikimedia Commons、英文维基信息框、公司官网）。
- 取材来源：SEC EDGAR、Yahoo Finance、Wikipedia、公司官网。

## 安装与使用

1. 把本目录放进你的 agent skill 目录（或直接让 agent 读 `SKILL.md`）。
2. 复制 `templates/` 到独立数据目录 `data/`，准备上市公司总表 CSV
   （代码、公司名、CIK、交易所；可用 Nasdaq Trader 名单 + SEC EDGAR 构建）。
3. 复制 `config.example.env` 为 `.env` 填真实值，或在密钥管理器中设置同名变量；
   `.env` 已被 `.gitignore` 排除，绝不提交凭证。
4. 按 SKILL.md 流程逐轮运行：工人建草稿、主代理核对发布、记账、跟进。
   调度可用任意定时器（示例：每 5 分钟一轮；每周五合并核查）。

## 数据与凭证分离

- 本仓库只有 skill 本体（流程、规则、脚本、模板），不含运行数据、不含凭证。
- 运行数据（STATE/RECORD/PATCH_QUEUE/MERGER_TRACKING、总表、研究记录）
  放独立私有仓库；SEC 备案原文与封面图片体量大，不入 git，本地归档。
- 凭证只经环境变量注入，不写文件、不进仓库、不进日志。

## 许可证

保留所有权利（All rights reserved）。未经仓库所有者许可，不得复制、修改或分发。
