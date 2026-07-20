---
id: map-knowledge-organization-policy
title: 知识组织与来源规范
type: map
status: draft
maturity: seed
domains: [ICF]
aliases: []
related: []
prerequisites: []
source-citekeys: []
source-locators: []
generated-by: codex-assisted
created: 2026-07-17
last-reviewed:
---

# Scope

本页保留知识库结构规则的稳定记录，不包含或验证具体科学结论。

# Organization

- 顶层知识目录只表达宽泛、稳定的物理领域。
- MOC 以 Markdown 文件聚合具体主题、阅读路径和跨模块关系。
- 一篇普通知识笔记只有一个主要存储位置，但可以被多个 MOC 引用。
- 图片、公式、推导和物理解释可以共存于同一规范知识笔记。
- 不为尚不存在的具体主题批量创建空笔记或空 wiki link。

# Evidence and ingestion

- 默认一份来源文档对应一条来源索引和一篇完整来源笔记。
- 只有实际被知识库使用的位置需要精确 locator。
- MinerU 等解析输出只属于 `build/ingest/<source-id>/` 中间材料。
- 正式使用前必须对照原页面或 slide，只核查实际选入知识库的位置。

# Detailed policies

- [知识组织规则](knowledge-organization.md)
- [导入安全规则](ingestion-policy.md)
