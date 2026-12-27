# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

### Added
- `scripts/roundtable_route.py`：新增 `--format prompt`，把问题、路由理由和三位人格全文打包成可直接粘贴给任意长上下文 LLM 的提示词；默认仍输出 JSON，不改变现有调用方契约
- `scripts/roundtable_route.py`：新增 `money`（投资/理财/存款/消费）、`housing`（买房/房贷/租房）、`parenting`（孩子/教育/补习）三条路由规则，覆盖主题从 10 类扩到 13 类；此前"50 万闲钱怎么投""要不要买房""孩子要不要补课"都会落到通用兜底三角（曾国藩/尼采/陶勇）
- 路由输出新增 `matched_keywords`（list[str]），列出问题里命中的关键词，fallback 时为空；选人不再是无依据的黑箱

### Changed
- `tests/test_roundtable_route.py`：新增 4 个用例（理财/买房/亲子各一句真实问句 + fallback 无命中关键词），测试总数 10 → 14
- `tests/test_roundtable_prompt.py`：新增 4 个用例（三角角色顺序、人格全文、fallback 标记、默认 JSON 不变），测试总数 14 → 18
- README 与 SKILL 说明 13 类主题覆盖、`matched_keywords` 字段与 `--format prompt` 用法

### Fixed
- `scripts/roundtable_route.py`：纯 ASCII 关键词改为整词匹配，修复 `ai` 子串误命中 `email` / `wait` / `main` / `training`、`offer` 误命中 `offering` 导致的错误路由（含中文夹杂英文的问句）
- 并列命中时新增确定性裁决：命中总数相同则领域锚点词优先于「选择 / 意义 / 迷茫」等跨领域通用抽象词，修复「选择买房」「理财怎么选择」被规则定义顺序带到哲学三角（尼采）而非住房 / 理财三角的问题；裁决顺序为 命中总数 → 锚点词数 → 命中词总长度 → 规则顺序
- `tests/test_roundtable_route.py`：新增 `RouteMatchingRobustnessTest` 11 个用例（整词边界 6、并列裁决 4、CLI 端到端 1），全量测试 18 → 29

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
