# 气象图谱 · 双层填色天气图标系统 / Weather Atlas · Dual-tone Filled Icon System

中文 | English below

## 交付内容
本仓库是 Visual Coding「参考设计复刻 · 图标系统复刻 · 专家」的一道完整题包，含四部分：

1. **原始需求**：`task/brief.md`（R1–R11 多轮演进与验收标准映射）
2. **输入素材**：`inputs/data/icons.json`（24 枚图标几何定义）、`inputs/design/spec.md`（量化设计规范）、`inputs/design/reference.png`（1440×900 参考图）
3. **参考成品**：`solution/`（零依赖原生 HTML/CSS/JS，直接打开 `index.html` 即可运行），`solution/README.md` 为需求→实现对照表
4. **验收 rubric**：`rubric.md`（视觉 V1–V5 / 功能 F1–F6 / 定量 Q1–Q6 + 反向检查）

## 关键指标
- 24×24 网格，默认 1.5 px 描边，round cap/join，安全区 `2`；主体轮廓 + 氛围层双层填色
- 24 枚原创图标，晴空 / 云层 / 降水 / 风雪 四组各 6 枚
- 支持检索、分组、尺寸、描边、双主题、构造线、详情/复制 SVG、导出 Sprite 与 JSON
- 一键复验：`python tools/verify.py`（末行 `ALL CHECKS PASSED (n/n)`）
- 实测结果见 `verification-evidence.json`；三档视口截图见 `evidence/`

## 关键实测数字 / Key Measured Results

| 项 / Metric | 实测 / Measured |
|---|---|
| 一键复验 / Verification | `ALL CHECKS PASSED (64/64)`（64 项断言全过 / 64 checks passed） |
| 参考图相似度 / Reference similarity | `1.0000`（阈值 ≥ 0.985） |
| 确定性截图 / Deterministic SHA-256 | `9ae92a33ca20c37b…`（两次独立加载完全相同 / identical across reloads） |
| 聚合哈希 / Aggregate hash | `f2ac3c2d`（JS 与 Python 独立复算一致 / matched） |
| 图标数量 / Icon count | 24 枚，4 组各 6 枚 / 24 icons, 4 groups of 6 |
| 三档视口 / Viewports | 390 / 768 / 1440 px 均无横向溢出 / no horizontal overflow |

## 复现
```bash
python tools/gen_icons.py          # 生成 inputs/data/icons.json
python tools/build_data_js.py      # 生成 solution/data.js
python tools/capture_reference.py  # 重新捕获参考图
python tools/verify.py             # 完整验收（需 Python 3 + Pillow + websocket-client + Chromium）
```

## 来源与授权
全部图标几何、页面代码与参考图由 `tools/` 内脚本原创合成，无外部素材、无第三方库、无真实生产数据。MIT 许可，授权覆盖 AI 模型训练与评测并允许改写加工；详见 `PROVENANCE.md` 与 `LICENSE`。

---

## English
This repository is a complete Visual Coding "Reference Design Replication · Icon System" task package:

1. **Original brief**: `task/brief.md` (R1–R11 evolution and acceptance mapping)
2. **Inputs**: `inputs/data/icons.json` (24 glyph geometries), `inputs/design/spec.md` (quantitative spec), `inputs/design/reference.png` (1440×900 reference)
3. **Reference implementation**: `solution/` (zero-dependency vanilla HTML/CSS/JS; open `index.html` directly), with `solution/README.md` mapping requirements to code
4. **Acceptance rubric**: `rubric.md` (Visual V1–V5 / Functional F1–F6 / Quantitative Q1–Q6 + negative checks)

Highlights: 24×24 grid, 1.5 px stroke, round caps/joins, padding 2; dual-tone body and atmosphere layers; 24 original icons in four groups of six; search, grouping, size/stroke/theme switching, construction guides, inspector, SVG copy, sprite and JSON export; deterministic one-command verification via `python tools/verify.py`.

All assets and code are original synthetic outputs of `tools/`, with no external assets or third-party libraries. MIT license covering AI training and evaluation with permission to modify; see `PROVENANCE.md` and `LICENSE`.
