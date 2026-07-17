# ICF Knowledge Base

面向激光惯性约束聚变（ICF）物理研究的可维护 Markdown 知识库。本仓库以 Obsidian 作为本地编辑界面，以 Markdown、YAML Properties 和 LaTeX 保存知识，以 Git/GitHub 提供版本历史与审查。

当前知识结构按物理主题组织内容；YAML `type` 表示笔记的主要功能。仓库不包含原始 PDF/PPTX 等来源文件，也未部署 Quartz。

## 快速开始

1. 在 Obsidian 中打开本仓库根目录，不要只打开 `content/`。
2. 从 `templates/` 选择与笔记主要功能一致的模板。
3. 将知识笔记放入相应物理主题目录；临时记录先放入 `content/90-inbox/`。
4. 填写稳定且唯一的英文 `id`，新笔记默认保持 `status: draft`。
5. 运行本地检查：

```bash
python scripts/validate/validate_kb.py
python scripts/graph/build_graph.py
python -m unittest discover tests
```

Obsidian 配置继续使用：

- 附件目录：`assets/`
- 模板目录：`templates/`
- 新笔记默认目录：`content/90-inbox/`

## 目录结构

```text
content/
├─ 00-system/
├─ 01-maps/
├─ 10-knowledge/
│  ├─ foundations/
│  │  ├─ plasma-parameters/
│  │  └─ plasma-waves/
│  ├─ laser-plasma-interaction/
│  │  ├─ sbs/
│  │  ├─ srs/
│  │  ├─ cbet/
│  │  └─ absorption/
│  ├─ laser-target-coupling/
│  ├─ hydrodynamics-and-implosion/
│  └─ diagnostics-and-data-analysis/
├─ 20-evidence/
│  ├─ sources/
│  │  ├─ textbooks/
│  │  ├─ papers/
│  │  ├─ slides/
│  │  └─ reports/
│  ├─ experiments/
│  └─ simulations/
├─ 30-research/
│  ├─ questions/
│  ├─ ideas/
│  └─ bridges/
├─ 40-projects/
├─ 90-inbox/
└─ 99-archive/
```

`assets/`、`source-index/`、`templates/`、`scripts/`、`tests/`、`build/`、`docs/` 和 `.obsidian/` 保留在仓库根目录。

## 主题目录与 YAML type

目录表达物理主题，不能从目录名推断笔记类型。支持的 `type` 为：

`concept`、`process`、`equation`、`model`、`diagnostic`、`source`、`experiment`、`simulation`、`question`、`idea`、`bridge`、`project` 和 `map`。

同一个主题目录可以同时包含多种 type。一篇笔记只有一个主要 type，但可以同时包含公式、物理图像、示意图、推导、适用条件、实验表现和来源说明。不要因为公式与图片的表现形式不同而机械拆成两篇笔记。

同一物理对象只保留一篇规范知识笔记。教材、slide、论文或实验记录可以从不同角度共同支持它，不按来源复制内容基本相同的知识笔记，也不自动合并尚未人工确认语义等价的现有笔记。

## 来源与精确定位

默认一份原始文档对应一篇 `source` 笔记。只有真正被知识笔记引用的位置才需要记录章节、页码、公式号、图号或 slide 编号；不要求逐页建立笔记或校核尚未入库的内容。

`source-locators` 必须以 citekey 开头：

```yaml
source-citekeys:
  - Kruer1988
  - LPI-course-slides

source-locators:
  - "Kruer1988: Chapter 7, TODO: confirm exact pages"
  - "LPI-course-slides: Slide 18"
```

`draft` 可暂留明确的 `TODO:` 或 `NEEDS HUMAN REVIEW:`，但 locator 的 citekey 仍须存在于 `source-citekeys`。`reviewed` 与 `validated` 不允许待确认 locator。多个来源之间存在差异时应显式记录，不得自动选择其中一个作为结论；必要时创建 `question` 笔记。

来源笔记按材料形式放入 `content/20-evidence/sources/` 下的对应目录。`source` 可选 `subtype` 为 `textbook`、`journal-article`、`slide-deck`、`report` 或 `source-fragment`。只有复杂且重要、自动解析无法恢复语义的页面才考虑 fragment；fragment 必须链接完整来源笔记，不能按页或 slide 批量创建。

## 图片与公式

解释公式、模型或物理过程的图片直接嵌入对应知识笔记，默认不建立独立图片笔记。只有图片需要独立解释、维护或跨主题复用时，才考虑图片说明笔记。

长期保留的来源图片建议放在 `assets/figures/sources/<source-id>/`；自行绘制或重绘的示意图建议放在 `assets/diagrams/<topic>/`。图片附近必须记录来源笔记、原始页码或 slide 编号，以及图片在当前笔记中的作用。不得自动复制整套教材或 slide 的全部图片。

## 原始材料与 MinerU

原始 PDF、PPT、PPTX、DOC 和 DOCX 位于仓库外，只在 `source-index/` 保存文本索引。MinerU 输出是候选转录，不是正式知识内容；全部写入被忽略的 `build/ingest/<source-id>/`，不得提交，也不得直接移入 `content/`。

正式流程是：原始文档 → MinerU 候选转录 → 页面或 slide 渲染图 → 选择实际需要的内容 → 对照原页面检查 → 创建或更新规范知识笔记。只检查实际选入知识库的位置。完整规则见 [docs/ingestion-policy.md](docs/ingestion-policy.md)。

## 状态与自动检查

- `draft`：尚未完成系统人工审阅。
- `reviewed`：已由研究者审阅，但尚未达到验证标准。
- `validated`：来源、适用条件与内容均由研究者确认。
- `deprecated`：内容已过时或被替代，保留用于历史追踪。

Codex 只能创建或维护 `draft`，不得自行升级状态。校验器检查 YAML、链接、来源定位、图片、目录和受控文件；图谱节点类型始终读取 YAML `type`，输出写入 `build/`。未来静态网站方案见 [docs/future-quartz-integration.md](docs/future-quartz-integration.md)。

