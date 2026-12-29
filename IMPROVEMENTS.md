# 第二轮打磨记录 / Round-2 improvement log

- 无障碍：`solution/styles.css` 追加 `:focus-visible` 焦点框与 `prefers-reduced-motion` 降级规则。
- 文档：README 顶部加首屏截图，新增「已知边界」一节。
- 验证：`tools/verify.py` 追加 6 条通用断言（focus-visible、reduced-motion、可聚焦控件、README 截图、README 已知边界）+ 本包边界断言；总数 64 → 69，`python tools/verify.py` 全过（69/69）。
- 未改动页面默认视觉与 `reference.png`（焦点样式只在聚焦时生效）；参考图未重拍。

## Round 3

- 校验增强：`<html lang>` + viewport meta 存在、无内联 `onclick`、所有可交互控件 `tabIndex >= 0`（仍在 Tab 序列里）；本包数值稳定性扫描（见 verify.py 的 `stability:` 断言）。
- 复验总数 69 → 72，`python tools/verify.py` 全过（72/72）。

## Round 4

- 新增 `ACCEPTANCE.md`：五条验收标准逐条对照 + 一键复验命令 + 内容深度事实表。
- README 追加 768 / 390 两档截图与 ACCEPTANCE 链接。
