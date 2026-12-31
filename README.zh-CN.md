# Skills

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-agentskills.io-blue)](https://agentskills.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)

[English](./README.md) | 简体中文

个人开源的生产级 [Agent Skills](https://agentskills.io) 合集，聚焦 TypeScript、Vue/React、Rust、Python、技术架构绘图等软件工程日常工作流。

## 快速开始

使用标准 [Skills CLI](https://github.com/vercel-labs/skills) 一键安装（兼容 Claude Code、Cursor、Gemini CLI、Codex、GitHub Copilot、Windsurf、OpenCode、Cline 等支持 Agent Skills 的工具）：

```bash
# 交互式选择要安装的 Skill（安装到当前项目）
npx skills add madebyzan/skills

# 按需安装单个 Skill 到当前项目
npx skills add madebyzan/skills -s naming-conventions

# 全局安装到当前用户目录
npx skills add madebyzan/skills -s naming-conventions -g

# 指定 Agent 非交互式安装
npx skills add madebyzan/skills -s naming-conventions -a claude-code -a cursor -y
```

### 检查更新与管理

```bash
# 检查可用更新
npx skills check

# 更新已安装的 Skills（全局安装加 -g）
npx skills update

# 查看已安装列表
npx skills list

# 卸载指定 Skill
npx skills remove naming-conventions
```

### 手动安装

将 `skills/<skill-name>/` 目录复制到对应 Agent 的 skills 目录即可：

- 项目级：`.agents/skills/<skill-name>/` 或 `.claude/skills/<skill-name>/`
- 全局级：`~/.agents/skills/<skill-name>/` 或 `~/.claude/skills/<skill-name>/`

## 已收录 Skills

| Skill | 简介 | 文档 |
| --- | --- | --- |
| [`naming-conventions`](./skills/naming-conventions/) | 面向 TypeScript/Vue/React、Rust 与 Python 的领域驱动命名规范，内置零依赖 Python 3.9+ 结构审计脚本与模块化语言参考。 | [中文说明](./skills/naming-conventions/README.zh-CN.md) · [English](./skills/naming-conventions/README.md) · [SKILL.md](./skills/naming-conventions/SKILL.md) |
| [`handdrawn-architecture-diagram`](./skills/handdrawn-architecture-diagram/) | 基于结构化 JSON IR 确定性编译生成专业级英文手绘软件架构图（纯前端 SVG/HTML，无需生图模型），支持纯白白板与水彩双主题切换、零闪烁交互检视以及字体完整内嵌的 SVG / 2× PNG 导出。 | [中文说明](./skills/handdrawn-architecture-diagram/README.zh-CN.md) · [English](./skills/handdrawn-architecture-diagram/README.md) · [SKILL.md](./skills/handdrawn-architecture-diagram/SKILL.md) |

## 仓库结构

每个 Skill 遵循 `agentskills.io` 渐进式披露规范，独立存放于 `skills/<skill-name>/` 下：

```text
skills/
├── skills/
│   ├── handdrawn-architecture-diagram/
│   │   ├── SKILL.md
│   │   ├── README.md
│   │   ├── README.zh-CN.md
│   │   ├── references/
│   │   │   ├── architecture-method.md
│   │   │   ├── ir-schema.md
│   │   │   ├── prompt-library.md
│   │   │   └── visual-language.md
│   │   ├── templates/
│   │   │   ├── architecture-brief.md
│   │   │   └── ir-handdrawn-renderer.html
│   │   └── examples/
│   │       ├── knovum-architecture.ir.json
│   │       └── support-qa-pipeline.md
│   └── naming-conventions/
│       ├── SKILL.md
│       ├── README.md
│       ├── README.zh-CN.md
│       ├── scripts/
│       │   ├── audit_naming.py
│       │   └── naming_audit/
│       │       ├── discovery.py
│       │       ├── models.py
│       │       ├── preprocess.py
│       │       ├── extractors/
│       │       └── rules/
│       └── references/
│           ├── api-events-data.md
│           ├── examples.md
│           ├── python.md
│           ├── rust.md
│           ├── typescript-frontend.md
│           └── verb-lexicon.md
├── tests/
│   └── test_audit_naming.py
├── LICENSE
├── README.md
└── README.zh-CN.md
```

## 本地测试

运行内置脚本的单元测试（仅需 Python 3.9+ 标准库，无第三方依赖）：

```bash
python3 -m unittest discover -s tests -v
```

## 开源协议

[MIT](./LICENSE)
