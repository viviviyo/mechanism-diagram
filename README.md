# mechanism-diagram · 生物机制与通路图

把论文或结构化描述变成可编辑的生物机制/通路图：实体成框并按区室分组，关系成箭头并区分激活、抑制、传递；
每条关系带原文行号与引文，图例说明箭头语义，输出 SVG（文字可编辑）+ PNG/PDF。

> 参赛作品 · 玻尔 Playground 郑大分站赛 第二期 · 生物机制图与通路图

## 快速开始

```bash
pip install -r requirements.txt

# 通路图夹具
python scripts/run_case.py --input tests/fixtures/pathway --out _out/pathway

# 回归测试
python -m unittest discover -s tests
```

自编通路夹具输出：

- 5 个节点、4 条关系；
- 激活/抑制/传递三种样式，抑制用红色 T 形头；
- 每条关系带 `evidence.line` + `quote`；
- SVG 图例含「激活 / 促进、抑制 / 阻断、传递 / 其他」；
- `status=ok`，0 个致命问题；
- 21 项回归测试通过。

## 目录

```
scripts/
├── run_case.py   入口：读材料 → 建图模型 → 布局 → SVG/PNG/PDF → 专项自查 → result.json
├── model.py      结构化描述优先；否则从原文抽关系三元组，关系词映射样式
├── diagram.py    分层布局、区室分组、直角折线、SVG（含图例）、图面自查
├── out_mpl.py    PNG(300dpi)+PDF(fonttype=42)，与 SVG 共用同一份英寸坐标
tests/            21 项回归 + pathway 夹具
```

## 判断标准

1. **方向**：激活/促进 → 实线箭头；抑制/阻断 → 红色 T 形头；传递/间接 → 虚线。
2. **证据**：每条关系有原文行号与原句；没有依据的边不画或标待核。
3. **区室**：节点按胞外/胞内/细胞核/膜分组，组名写进图。
4. **图例**：三种箭头语义在图例里说明；没有图注会报警。
5. **实体保真**：基因/蛋白/化合物名一字不改，`LABEL_NOT_IN_SOURCE` 为致命错误。

## 专项自查

`EDGE_RELATION_MISSING`、`EDGE_EVIDENCE_MISSING`、`INHIBIT_STYLE_WRONG`、
`INHIBIT_LABEL_MISMATCH`、`COMPARTMENT_MISSING`、`LEGEND_MISSING`，
以及原有的空标签、悬空箭头、实体改写、重叠与折行检查。

## 限制

- 文本输入拿不到图内小图标：框里是文字与层级色，需要图标时在 SVG 里自行插图。
- 布局是分层直排，环状/交叉密集的通路会显得拥挤，建议拆成多面板。
- 不做领域判断：机制方向与真伪由作者/评审负责，本 Skill 只保证「图上写的都能回到原文」。

MIT
