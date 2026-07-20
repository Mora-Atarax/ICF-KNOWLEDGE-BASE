# Contributing

1. 每次修改聚焦一个明确问题，避免混入无关重构。
2. 在 `00_` 至 `60_` 的宽泛物理模块中选择一个主要存储位置；使用 YAML `type` 表示笔记主要功能，不按 type 建目录。
3. 同一个知识对象只维护一篇规范知识笔记。跨主题关系通过多个 MOC 引用同一文件，不复制正文。
4. 新增或调整正式笔记后，更新所有相关 MOC；尚未创建的主题只写普通待办，不创建空链接或空知识笔记。
5. 普通知识笔记使用稳定主题名称，不添加目录编号、版本号或临时状态词。
6. 图片、公式、推导和物理解释可以共存于同一笔记。只有需要独立维护或复用时才拆分。
7. 新科学笔记默认保持 `status: draft`。科学结论进入 `reviewed` 或 `validated` 前，必须补齐可核查且 citekey 匹配的 locator。
8. 默认一份文档建立一篇来源笔记；不要逐页或逐 slide 批量创建 `source-fragment`。
9. 原始 PDF/PPTX/DOCX 等二进制材料保存在仓库外。MinerU 原始输出仅写入 `build/ingest/<source-id>/`，不得提交或直接作为正式笔记。
10. 图片进入正式知识笔记时，在图片附近记录来源笔记、原始位置和用途；未被选中的解析图片留在 `build/ingest/`。
11. 提交前运行：

```bash
python scripts/validate/validate_kb.py
python scripts/graph/build_graph.py
python -m unittest discover tests
```

12. 在 Pull Request 中说明修改目标、来源依据、实际检查结果和仍需人工复核的内容。
