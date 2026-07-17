# Source index

本目录只保存文本索引（Markdown、YAML、JSON 或 CSV），不保存原始 PDF、PPT/PPTX、DOC/DOCX 或其他来源二进制文件。

默认一份原始文档对应一条索引记录和一篇完整来源笔记。索引记录应包含稳定 citekey、材料形式、经核实的作者与标题、受控存储位置、加密哈希、版本、访问日期，以及版权或共享状态。

精确页码、章节、公式号、图号或 slide 编号只记录实际被知识库引用的位置。不要求对未使用内容逐页校核。`source-locators` 中每条位置都必须以本索引中的 citekey 开头，例如：

```yaml
- "LPI-course-slides: Slide 18"
```

MinerU 和其他解析器的输出不属于 source index，也不是正式来源笔记；它们只保存在被 Git 忽略的 `build/ingest/<source-id>/`。来源笔记负责说明文档范围、实际使用的位置、提取限制、链接的规范知识笔记和人工检查状态，而不是撰写普通全文摘要。

