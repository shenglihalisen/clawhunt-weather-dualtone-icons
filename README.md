# 气象图谱 · 双层填色天气图标系统

![首屏截图](evidence/shot_1440.png)

![768px](evidence/shot_768.png) · ![390px](evidence/shot_390.png)


给一款天气 App 做的 24 枚天气图标：主体轮廓 + 一层 28% 不透明度的氛围色（太阳、水滴、雪花、光弧），24×24 网格、1.5 px 描边、圆头圆角。按「晴空 / 云层 / 降水 / 风雪」四组各 6 枚。

## 怎么跑

双击 `solution/index.html`，或者 `cd solution && python -m http.server 8000`。

## 仓库里有什么

- `task/brief.md` —— 需求书（R1–R11）
- `inputs/data/icons.json` —— 24 枚图标的几何定义（含双层填色角色）
- `inputs/design/spec.md` —— 网格、描边、安全区 2、双层配色与主题规范；`reference.png` 是 1440×900 参考截图
- `solution/` —— `index.html` / `styles.css` / `app.js` / `data.js`
- `rubric.md` —— 评分表（V1–V5 / F1–F6 / Q1–Q6）
- `tools/` —— `gen_icons.py`、`build_data_js.py`、`capture_reference.py`、`verify.py`

## 实测

| 项 | 结果 |
|---|---|
| `python tools/verify.py` | 72/72 |
| 参考截图相似度 | 1.0000 |
| 确定性截图 SHA-256 | `9ae92a33…`（两次独立加载相同） |
| 聚合哈希（JS vs Python） | `f2ac3c2d`，一致 |
| 图标数量 | 24 枚，4 组 × 6 |
| 视口 | 390 / 768 / 1440 无横向滚动 |

## 说明

- 四个语义角色：`p` 主体轮廓、`s` 辅助结构、`a` 氛围层（`fill-opacity="0.28"`）、`d` 实心点。
- 主题两套：「夜象暗 / 晴昼亮」，角色色映射在 `inputs/design/spec.md`。
- 每枚图标 3–6 个原语；同名/同 ID 不允许；导出 Sprite 与 JSON 必须与 `icons.json` 独立复算一致。

> 逐条验收自查：[ACCEPTANCE.md](ACCEPTANCE.md)

## 已知边界

- 氛围层固定 28% 不透明度，深浅主题下观感不同但数值不变。
- 图标几何由脚本生成，改几何需重跑生成与打包脚本。

## 授权

MIT。几何、规范、参考图均为原创。详见 `PROVENANCE.md`。

---

**English.** A 24-icon dual-tone weather set for a weather app: a solid outline layer plus a 28%-opacity accent layer (sun, droplets, flakes, arcs) on a 24×24 grid with 1.5 px strokes, in four groups of six (clear, cloud, rain, snow/wind). Search, group filter, size/stroke switching, night/day themes, guides, SVG copy and sprite/JSON export; `python tools/verify.py` runs 72 checks with a JS==Python aggregate hash. MIT.
