# Contributing

1. 每次修改聚焦一个明确问题，避免混入无关重构。
2. 新建笔记时选取主要类型和对应模板；默认保持 `status: draft`。
3. 科学结论进入 `reviewed` 或 `validated` 前，补齐可核查的 `source-citekeys` 与 `source-locators`。
4. 不提交原始 PDF/PPTX/DOCX 等二进制材料，不手工编辑 `build/` 产物。
5. 提交前运行：

```bash
python scripts/validate/validate_kb.py
python scripts/graph/build_graph.py
python -m unittest discover tests
```

6. 在 Pull Request 中说明修改目标、来源依据、实际检查结果和仍需人工复核的内容。

