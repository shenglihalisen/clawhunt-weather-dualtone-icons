# 参考成品实现对照 / Reference Implementation Map

| 原始需求 | 实现位置 |
|---|---|
| R1 可交互网页预览 | `index.html` + `styles.css` + `app.js` |
| R2 24×24 / 1.5 px / round / padding 2 | `app.js svgOf()`、`data.js`、`styles.css` |
| R3 构造基准与构造线 | `app.js guidesMarkup()`、`#guides` 复选框 |
| R4 24 枚四组图标 | `data.js`（由 `inputs/data/icons.json` 生成） |
| R5 两套主题与颜色角色 | `app.js roleColor()`、`styles.css :root` 与 `body[data-theme=light]` |
| R6 检索与分组、计数与空态 | `app.js filtered()` / `renderGrid()`、`#q` / `#group` / `#count` / `#empty` |
| R7 尺寸与描边切换 | `#size` / `#stroke` → `app.js set()` |
| R8 详情面板、复制 SVG、键盘选择 | `renderInspector()`、`#btn-copy`、grid keydown |
| R9 导出 Sprite 与 JSON | `app.js sprite()`、`#btn-sprite` / `#btn-json` |
| R10 零依赖、离线运行 | 仅本地 `data.js` / `app.js` / `styles.css`，无外部请求 |
| R11 来源与授权 | 见仓库根 `PROVENANCE.md`、`LICENSE` |

## 运行
直接用浏览器打开 `index.html`，或在 `solution/` 目录执行 `python -m http.server 8000` 后访问 `http://127.0.0.1:8000/`.
