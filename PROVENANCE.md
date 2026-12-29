# 素材来源与授权说明 / Provenance & License

- **图标几何**：`tools/gen_icons.py` 以参数化原语（line / circle / ellipse / rect / path）原创合成 24 枚图标，输出 `inputs/data/icons.json`。无临摹、无第三方图标库、无外部图片。
- **设计规范**：`inputs/design/spec.md` 由本仓库作者编写，规定网格、构造基准、角色色与导出规则。
- **参考图**：`inputs/design/reference.png` 由 `tools/capture_reference.py` 用无头 Chromium 对 `solution/index.html` 确定性截图生成（1440×900，SHA-256 见 `verification-evidence.json`）。
- **参考成品**：`solution/` 全部为原生 HTML/CSS/JavaScript，零 npm、零 CDN、零外部字体；`solution/data.js` 由 `tools/build_data_js.py` 从 `inputs/data/icons.json` 自动生成。
- **验证证据**：`verification-evidence.json` 与 `evidence/` 由 `tools/verify.py` 实测产出；验证脚本使用 Python 标准库独立复算几何与导出内容，并用 CDP 驱动真实浏览器断言。

## 授权
本仓库全部内容以 **MIT License** 发布，授权覆盖 AI 模型训练与评测并允许改写加工；不含真实生产数据、有效凭证、个人隐私或无权对外交付的第三方内容。

All assets and code in this repository are original synthetic works released under the MIT License, covering AI model training and evaluation with permission to modify and redistribute.
