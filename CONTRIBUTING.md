# Contributing

1. 每次修改聚焦一个明确问题，避免混入无关重构。
2. 按物理主题选择 `content/10-knowledge/` 子目录；使用 YAML `type` 表示笔记主要功能，不按 type 建目录。
3. 同一个知识对象只维护一篇规范知识笔记。多个来源通过 `source-citekeys`、`source-locators` 和 Evidence map 共同支持该笔记。
4. 图片、公式、推导和物理解释可以共存于同一笔记。只有需要独立维护或复用时才拆分。
5. 新笔记默认保持 `status: draft`。科学结论进入 `reviewed` 或 `validated` 前，必须补齐可核查且 citekey 匹配的 locator，并清除待确认标记。
6. 默认一份文档建立一篇来源笔记；不要逐页或逐 slide 批量创建 `source-fragment`。
7. 原始 PDF/PPTX/DOCX 等二进制材料保存在仓库外。MinerU 原始输出仅写入 `build/ingest/<source-id>/`，不得提交或直接作为正式笔记。
8. 图片进入正式知识笔记时，在图片附近记录来源笔记、原始位置和用途；未被选中的解析图片留在 `build/ingest/`。
9. 提交前运行：

```bash
python scripts/validate/validate_kb.py
python scripts/graph/build_graph.py
python -m unittest discover tests
```

10. 在 Pull Request 中说明修改目标、来源依据、实际检查结果和仍需人工复核的内容。

