# 验收 Rubric · 气象图谱 · 双层填色天气图标系统

> 每项均为可判定「是 / 否」的达标条件；复验命令 `python tools/verify.py`。

## 视觉 V1–V5
| ID | 判定条件 | 验证位置 |
|---|---|---|
| V1 | 全部 24 枚图标使用 `24×24` viewBox、`1.5 px` 默认描边、`round` cap/join，安全区 `2` | `inputs/design/spec.md`、`verify.py` spec invariants |
| V2 | 每枚图标由 `3–6` 个几何原语构成，全部数值坐标落在 `0..24` | `verify.py` coordinate checks |
| V3 | 晴空 / 云层 / 降水 / 风雪 四组各 6 枚，名称与 ID 唯一，可辨识对应语义 | `verify.py` group / unique checks；参考图目检 |
| V4 | 两套主题下角色色映射严格符合规范，强调色仅用于 `a`/`d` | `solution/app.js roleColor`、`verify.py` theme check |
| V5 | 参考成品 1440×900 截图与 `inputs/design/reference.png` 相似度 ≥ 0.985（实测 `1.0000`；通道差 > 12/255 像素 ≤ 1.5%） | `verify.py` reference similarity |

## 功能 F1–F6
| ID | 判定条件 | 验证位置 |
|---|---|---|
| F1 | 检索「雷暴」仅剩 1 张卡片且 `data-id=thunder`；清空恢复 24 张 | `verify.py` search check |
| F2 | 分组筛选「降水」显示 6 张卡片 | `verify.py` group check |
| F3 | 尺寸切换 64 px 后卡片 SVG `width=64`；描边切换 2 px 后 `stroke-width=2` | `verify.py` size / stroke check |
| F4 | 主题切换至亮色后 `body[data-theme=light]` 且主色符合规范；构造线开关显示 `#stage svg.guides` | `verify.py` theme / guides check |
| F5 | 点击卡片与键盘 Enter 均能选中，详情面板显示名称且源码等于独立复算 SVG；复制 SVG 输出一致 | `verify.py` selection / copy / keyboard check |
| F6 | 导出 SVG Sprite 与几何 JSON，内容与 `icons.json` 独立复算完全一致 | `verify.py` export checks |

## 定量 Q1–Q6
| ID | 判定条件 | 验证位置 |
|---|---|---|
| Q1 | 图标总数 `24`，分组数 `4`，每组 `6` 枚 | `verify.py` |
| Q2 | `solution/data.js` 内嵌 `ICON_SPEC` 与 `inputs/data/icons.json` 深度相等 | `verify.py` `data.js == icons.json` |
| Q3 | `solution/` 除 SVG `xmlns` 外无 `http(s)://` 引用；加载资源全部来自 `127.0.0.1`；console error = 0 | `verify.py` offline / resource / console checks |
| Q4 | 三档视口 390 / 768 / 1440 下 `scrollWidth <= innerWidth` | `verify.py` viewport checks |
| Q5 | 确定性：同状态两次独立加载截图 SHA-256 完全相同（实测 `9ae92a33ca20c37b…`）；JS 聚合哈希与 Python 独立复算一致（实测 `f2ac3c2d`） | `verify.py` determinism / aggHash checks |
| Q6 | `python tools/verify.py` 末行 `ALL CHECKS PASSED (n/n)` | `verification-evidence.json` |

## 反向检查
- 若图标出现超出网格边界、描边不一致、名称重复或导出内容与数据源不符，判定不通过。
- 若页面依赖外部字体、CDN、远端图片或第三方库，判定不通过。
- 若参考图与参考成品截图不一致，或复验脚本存在硬编码假断言，判定不通过。
