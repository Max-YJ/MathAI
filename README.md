# MathAI

使用大语言模型（LLM）解决从简单到复杂的数学问题的代码库与知识框架。

## 先试一课：互动数学课堂

下载并解压仓库，双击根目录的 [`index.html`](index.html)，用现代浏览器打开。保留旁边的 `classroom/` 文件夹即可离线学习，无需 Cursor、Python、Node 或模型密钥。GitHub 文件页只展示源码。

第一课先点两块绿色长方形，再改变边长。为什么只算两个正方形会漏掉面积？沿着「动手探索 → 拆解推理 → 完整证明 → 举一反三」寻找答案。每一步可以暂停、回看、展开补充解释，也可以直接选阶段。

- 完全平方公式 → 奇数的平方 → √2 的无理性：从面积展开过渡到奇偶性，再把奇偶引理用进反证法。
- 鸽巢原理 → 等腰三角形 → 正弦极限：从计数上界、辅助线到用两个三角形夹住扇形。
- **练习场**：用三个连续整数练习拆分目标和检验反例。**AI 前沿**：对照每课的易错点审查模型的推理，阅读来源链接时需要联网。

答对各课的迁移题会记录完成进度。笔记、进度和主题只尝试保存在当前浏览器，文件换路径、隐私模式或禁用本地存储可能导致记录不可用。互动反馈由预写的教学内容提供，不上传答题数据，也不调用在线 AI。

## 仓库结构

| 目录 | 说明 |
|------|------|
| [`classroom/`](classroom/) | **互动课堂** — 教学脚本、可操作图解与离线练习 |
| [`problems/`](problems/) | **问题库** — 按领域与难度分类的数学题目，含标准格式与示例 |
| [`knowledge/`](knowledge/) | **数学知识库** — 概念、定理、公式与解题套路 |
| [`tools/`](tools/) | **通用工具** — SymPy 计算、LaTeX 处理、答案验证等 Python 工具 |
| [`skills/`](skills/) | **Skills** — 供 Cursor Agent 使用的数学解题工作流 |
| [`links/`](links/) | **外部链接** — 论文、算法、论坛、开源项目等精选资源 |
| [`brainstorm/`](brainstorm/) | **头脑风暴** — 解题策略模板与思维框架 |
| [`maintenance/`](maintenance/) | **维护管理** — 贡献指南、变更日志、治理规范 |
| [`resources/`](resources/) | **资源收集** — 教材、课程、数据集等学习资源 |
| [`papers/`](papers/) | **论文精读** — 精读模板、知识沉淀、论文衍生 Skills |
| [`hot-topics/`](hot-topics/) | **热点榜单** — 数学与 AI 交叉领域的热点追踪 |
| [`formal/`](formal/) | **形式化数学** — Lean 4 + mathlib 证明与三栏案例 |
| [`canvases/`](canvases/) | **Cursor Canvas 课件** — AI 数学推导讲座与「数学领域 AI 最新进展」 |

## 核心模块

### 用 AI 解微积分

| 资源 | 说明 |
|------|------|
| [`knowledge/calculus/`](knowledge/calculus/) | 策略、公式、极限/导数/积分知识 |
| [`skills/calculus-solver/`](skills/calculus-solver/) | **严格求解 Skill** — 每步 SymPy 校验 |
| [`tools/calculus_verify.py`](tools/calculus_verify.py) | 导数/积分/极限/步骤链验证 |
| [`problems/calculus/`](problems/calculus/) | 5 道经典案例（含自动验证） |

### 用 AI 精读论文

| 资源 | 说明 |
|------|------|
| [`papers/`](papers/) | 精读模板、知识沉淀目录 |
| [`skills/paper-deep-read/`](skills/paper-deep-read/) | **论文精读 Skill** |
| [`skills/from-paper/`](skills/from-paper/) | 从论文提炼的可复用 Skills |
| [`papers/digests/`](papers/digests/) | 已完成精读（示例：过程监督论文） |

### 数学知识 × 逻辑推理 × Lean

| 资源 | 说明 |
|------|------|
| [`knowledge/formalization/`](knowledge/formalization/) | 原子推理结构、Lean 可信边界 |
| [`knowledge/formalization/mathlib-mapping.md`](knowledge/formalization/mathlib-mapping.md) | 知识条目到 mathlib API 的映射 |
| [`skills/lean-formalization/`](skills/lean-formalization/) | 自然语言证明转 Lean 的严格工作流 |
| [`formal/lean/`](formal/lean/) | 可编译的逻辑、代数、微积分证明 |
| [`formal/examples/`](formal/examples/) | “自然语言—Lean—中文解释”三栏案例 |

## Cursor Canvas 课件（保留版）

仓库内提供可交互的 Cursor Canvas 课程课件（推导讲座 + 「数学领域 AI 最新进展」模块）：

- 打开 [`canvases/ai-math-derivation-course.canvas.tsx`](canvases/ai-math-derivation-course.canvas.tsx)
- 在 Cursor 中用 Canvas 预览/侧栏打开该文件即可浏览

**EN:** Open the file above in Cursor and view it as a Canvas to follow the AI math derivation lecture and the “Latest Progress of AI in Mathematics” module.

## 快速开始

### 1. 安装依赖

```bash
pip install -r tools/requirements.txt
```

### 2. 用 LLM 解题

在 Cursor 中打开本仓库，根据题目类型选用对应 Skill：

- 逐步推导 → `skills/solve-step-by-step/`
- **微积分（严格校验）** → `skills/calculus-solver/`
- 竞赛证明 → `skills/olympiad-proof/`
- 数值计算 → `skills/numerical-computation/`
- 几何可视化 → `skills/geometry-visualization/`
- **论文精读** → `skills/paper-deep-read/`
- **形式化验证** → `skills/lean-formalization/`

### 3. 添加新题目

参考 [`problems/templates/problem-template.yaml`](problems/templates/problem-template.yaml) 编写题目，放入对应领域目录。

### 4. 验证答案

```bash
python3 -m tools.verify --problem problems/algebra/quadratic-roots.yaml
python3 -m tools.calculus_verify derivative --expr "sin(x**2)" --claimed "2*x*cos(x**2)"
python3 tools/verify_lean.py
```

## 问题格式

每道题使用 YAML 描述，包含：

- `id` — 唯一标识
- `title` / `statement` — 题目标题与陈述
- `difficulty` — 1（入门）到 5（研究级）
- `tags` — 领域标签
- `hints` / `solution` — 提示与参考解答（可选）

详见 [`problems/README.md`](problems/README.md)。

## 贡献

欢迎提交题目、知识条目、工具改进与资源链接。请参阅 [`maintenance/CONTRIBUTING.md`](maintenance/CONTRIBUTING.md)。

修改网页课堂后，可使用 Node.js 22+ 和 Chrome 从仓库根目录执行离线浏览器测试（仅测试需要 Playwright，默认查找系统 Chrome，也可指定环境变量 `CHROME_BIN`）：

```bash
npm install --prefix /tmp/mathai-test playwright-core@latest
NODE_PATH=/tmp/mathai-test/node_modules node tests/classroom.cjs
```

## 许可证

MIT License — 详见 [LICENSE](LICENSE)。
