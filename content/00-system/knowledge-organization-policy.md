---
id: map-knowledge-organization-policy
title: 知识组织与来源规范
type: map
status: draft
maturity: seed
domains: [ICF]
aliases: []
related: ["[[激光等离子体相互作用导航]]"]
prerequisites: []
source-citekeys: []
source-locators: []
generated-by: codex-assisted
created: 2026-07-17
last-reviewed:
---

# Scope

本页记录知识库的结构规则，不包含或验证新的科学结论。

# Organization

- `content/10-knowledge/` 按物理主题组织。
- YAML `type` 表示笔记的主要功能，不能从目录名推断。
- 图片、公式、推导和物理解释可以共同存在于一篇规范知识笔记。
- 多个来源可以共同支持同一个知识对象，不按来源复制知识笔记。

# Evidence

- 默认一份文档对应一篇完整来源笔记。
- 只有实际被知识笔记使用的位置需要精确 locator。
- `source-locators` 的每一项都以 `source-citekeys` 中存在的 citekey 开头。
- 来源差异必须显式记录，不自动裁决。

# Ingestion

MinerU 和其他解析输出只属于 `build/ingest/<source-id>/` 中间材料。正式使用前必须对照原页面或 slide，只核查实际选入知识库的位置。

# Detailed policies

- [Topic-based knowledge organization](../../docs/knowledge-organization.md)
- [Ingestion policy](../../docs/ingestion-policy.md)

# Related map

- [[激光等离子体相互作用导航]]

