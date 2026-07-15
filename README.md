# ICF Knowledge Base

面向激光惯性约束聚变（ICF）物理研究的可维护 Markdown 知识库。本仓库以 Obsidian 作为本地编辑界面，以 Markdown、YAML Properties 和 LaTeX 保存知识，以 Git/GitHub 提供版本历史与审查。

当前版本是第一阶段最小可用原型：已经包含结构、模板、示例链、元数据校验和图谱导出；尚未接入正式 PDF/PPTX 解析流程，也未部署 Quartz。

## 快速开始

1. 在 Obsidian 中选择“打开本地仓库”，选中本仓库根目录。
2. 从 `templates/` 选择与知识对象主要用途一致的模板。
3. 将新知识笔记放入对应的 `content/` 子目录；临时记录先放入 `content/90-inbox/`。
4. 填写稳定且唯一的英文 `id`，保留新笔记的 `status: draft`。
5. 运行本地检查：

```bash
python scripts/validate/validate_kb.py
python scripts/graph/build_graph.py
python -m unittest discover tests
```

## 目录

- `content/00-system/`：规范和术语规则。
- `content/01-maps/`：主题导航（Map of Content）。
- `content/10-concepts/`：物理量、术语、状态和抽象概念。
- `content/20-equations/`：需要独立维护、推导或复用的公式。
- `content/30-models/`：理论、数值和近似模型。
- `content/40-processes/`：物理过程。
- `content/50-diagnostics/`：诊断、标定和数据处理方法。
- `content/60-evidence/`：来源、实验和模拟记录。
- `content/70-research/`：问题、想法及可选的成熟 bridge。
- `content/80-projects/`：具体研究项目组织页。
- `content/90-inbox/`：未整理的临时内容。
- `content/99-archive/`：已归档内容。
- `assets/`：图片、公式图和示意图附件。
- `source-index/`：原始材料的路径、哈希、版本与版权状态索引。
- `templates/`：Obsidian 笔记模板。
- `scripts/`：导入、校验、图谱和导出工具。
- `build/`：自动生成结果，不作为人工编辑区。

## 笔记类型与拆分原则

支持 `concept`、`process`、`equation`、`model`、`diagnostic`、`source`、`experiment`、`simulation`、`question`、`idea`、`bridge`、`project` 和 `map`。

一篇笔记只设置一个主要 `type`，含义是它应有明确的主要用途，而不是把每个公式或段落机械拆开。仅当内容需要独立引用、修改、验证或复用时，才拆为独立笔记。

## 状态

- `draft`：草稿，尚未完成系统人工审阅。
- `reviewed`：已由研究者审阅，但尚未达到验证标准。
- `validated`：来源、适用条件与内容均由研究者确认。
- `deprecated`：内容已过时或被替代，保留用于历史追踪。

Codex 只能创建或维护 `draft`，不得自行升级状态。

## 来源材料

PDF、PPTX 等原始二进制材料不进入主仓库。请把它们存放在受控的本地目录、私有来源仓库或合规云存储中，只在 `source-index/` 保存索引。正式导入遵循“登记—解析—候选笔记—人工校核—合并”的流程。

## question、idea 与 bridge

- `question`：清楚记录尚未解决的问题、已知与未知。
- `idea`：记录尚未验证的研究设想，必须显式标明推测性质。
- `bridge`：当想法已能明确连接理论命题、适用区间、可观测量、诊断和验证方案时使用；初始化阶段不强制创建。

## 自动检查和图谱

校验器只读检查 `content/`，不会自动修复文件。图谱脚本解析 YAML 关系字段和正文内部链接，输出到 `build/knowledge-graph.json`、`build/orphan-notes.md` 和 `build/broken-links.md`。

未来静态网站方案见 [docs/future-quartz-integration.md](docs/future-quartz-integration.md)。

