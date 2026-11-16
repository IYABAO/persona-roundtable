# Changelog

All notable changes to this project will be documented in this file.

## v0.2.0 - 2026-11-16

### Added
- `scripts/roundtable_route.py`：离线三角路由 CLI，输入问题输出 `best / opponent / crossover` 三人、领域、理由和要读的人格文件路径；未命中主题时标记 `fallback`
- `tests/`：10 个离线测试，覆盖 42 人索引、五层结构、评分加总、三角角色不重复和 CLI JSON 输出
- `.github/workflows/test.yml`：Python 3.12 下运行 unittest

### Changed
- README 与 SKILL 增加 CLI 入口和“CLI 只选人、不生成发言”的边界
- 按 FIDELITY 42 行总分复算，文档平均分由 86.8 修正为 86.45

## v0.1.0 - 2026-11-09

### Added
- 42 份五层蒸馏人格文件（投资/创业/内容/哲学/体育/娱乐/健康跨界）
- 三角路由协议（最懂 + 反对者 + 跨界视角）
- 保真度评分卡 FIDELITY.md（5 维度，全部 A 级 ≥85）
- 人格文件模板 persona-template.md
- 2 个 few-shot 示例（35岁迷茫、买房）
- 官方复用 4 人（Elon Musk/乔布斯/纳瓦尔/张雪峰）
- 同组参考 10 人（时代少年团其他 6 人、one direction 其他 4 人）

### Changed
- 从 pengyouquan-skill 改名为 persona-roundtable
- 统一人数口径：42 本地 + 4 官方复用 + 10 同组参考 = 56 人

### Notes
- 对标 nuwa-skill（全部 A 级，平均 92 分）
- 当前平均 86.8 分，全部 A 级
