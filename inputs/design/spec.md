# 气象图谱 · 双层填色天气图标系统规范（v1.0.0）

## 1. 网格与构造
| 项 | 规定值 |
|---|---|
| 画布 / viewBox | `0 0 24 24` |
| 安全区（padding） | `2`（全部坐标落在 `0..24`） |
| 统一描边 | `1.5 px`（交互可切换 `1.25 / 1.5 / 2`） |
| 端点 / 连接 | `round` / `round` |
| 构造基准 | 主体轮廓 + 氛围层双层填色 |
| 图标数量 | `24` 枚，晴空 / 云层 / 降水 / 风雪 四组各 6 枚 |
| 每枚原语数 | `3–6` 个 SVG 几何原语（line / circle / ellipse / rect / path） |

## 2. 语义与颜色角色
| role | 含义 | 暗色主题 | 亮色主题 |
|---|---|---|---|
| `p` | 主体轮廓层 | #bcd8f5 | #2a5b8a |
| `s` | 辅助结构线 | #6f92ba | #7ba3c7 |
| `a` | 氛围层（28% 填充） | #ffcf6b | #e89b22 |
| `d` | 强调实心点 | #ffcf6b | #e89b22 |

## 3. 目录与命名
- 图标 id 使用小写英文短词，与 `inputs/data/icons.json` 一一对应；导出 symbol 命名为 `ico-<id>`。
- 全部素材与代码由 `tools/gen_icons.py` 参数化合成，无外部图片、字体、CDN 或第三方库。
- `solution/data.js` 由 `tools/build_data_js.py` 自动生成，运行时不发起网络请求。

## 4. 导出约定
- SVG Sprite：`viewBox="0 0 24 24"`，所有 symbol 统一 `stroke-width="1.5"`。
- 单图标 SVG：带 `data-icon` / `role="img"` / `aria-label`，可直接复制。
- JSON：含 `system / version / grid / stroke / icons`。
