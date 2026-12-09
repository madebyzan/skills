# naming-conventions

[English](./README.md) | 简体中文 · [返回 Skills 合集](../../README.zh-CN.md)

面向 **TypeScript / Vue / React**、**Rust** 与 **Python** 的生产级领域驱动命名规范 [Agent Skill](https://agentskills.io)。内置按需加载的模块化语言规范文档，以及零第三方依赖的 Python 3.9+ 自动化结构命名审计脚本。

## 安装

```bash
# 安装到当前项目
npx skills add madebyzan/skills -s naming-conventions

# 全局安装
npx skills add madebyzan/skills -s naming-conventions -g
```

## 核心能力

- **渐进式加载主规范 (`SKILL.md`)**：覆盖三大工作模式：
  1. **Design（从零设计命名）**：为新类型、函数、组件、Composable/Hook、模块、API 与事件提供领域职责清晰的命名方案。
  2. **Audit（代码 / PR / 目录审计）**：先跑结构化脚本，再做语义审查，按 `P0` / `P1` / `P2` 分级并标注契约影响面。
  3. **Refactor Plan（破坏性契约重构）**：明确区分本地安全重命名与跨边界破坏性重命名，输出原子迁移清单。
- **模块化语言参考 (`references/`)**：
  - `verb-lexicon.md`：生命周期、持久化、异步任务、查询、同步、权限等语义动词词典。
  - `api-events-data.md`：Command / Event / Handler 三元模型、跨语言序列化桥接（Serde / Pydantic）、单位/时间/货币安全、状态机替代布尔泥潭、错误码、数据库、环境变量、Feature Flags 与监控指标。
  - `typescript-frontend.md`：TypeScript / Vue / React 大小写矩阵、边界后缀、目录归属、Composable vs. Factory、设计 Token、i18n 键与测试规范。
  - `rust.md`：RFC 430、所有权转换前缀（`as_`/`to_`/`into_`/`from_`/`try_`）、模块布局、CQS（`queries/` vs. `commands/`）与测试规范。
  - `python.md`：PEP 8、Protocol/ABC、Pydantic 线协议模型 vs. 领域模型、异步命名、内置名遮蔽防范与 pytest 规范。
  - `examples.md`：典型 Before/After 重构对照示例。
- **零依赖自动化审计引擎 (`scripts/audit_naming.py` + `scripts/naming_audit/`)**：
  - 确定性结构缺陷检测（`STRUCTURAL`）：同名文件与目录冲突、特性目录 `index.ts`/`index.tsx` 桶文件、兜底文件/目录（`utils`、`common`、`types/`）、各语言命名风格违规、`schema/` 下重复 `-schema` 后缀、前端 `-database` 后缀。
  - 高信噪比语义候选扫描（`REVIEW`）：`_and_` 复合意图函数、否定布尔值、多行裸 `id` 参数、多位置布尔参数、缺单位数值字段/参数、以及模糊容器/载荷后缀（`*Card`、`*Box`、`*Panel`、`*Manager`、`*Detail`、`*Data`、`*Entry`、`*Record`、`*Info`、`*Summary`、`*Service`）。
  - 框架与真实项目豁免：支持 Next.js / Nuxt / SvelteKit 约定式路由、包入口 `src/index.ts`、标准 DOM/领域类型（`FormData`、`ImageData`、`DnsRecord`），并自动继承仓库根目录与审计目标目录的 `.namingignore`。

## 审计脚本 CLI 用法

仅依赖 Python 3.9+ 标准库，无需安装任何第三方包。

```bash
# 审计整个目录（默认输出 Markdown 报告）
python3 scripts/audit_naming.py ./src

# 仅审计本地 git 已修改、已暂存与未跟踪文件
python3 scripts/audit_naming.py . --changed-only

# CI PR 门禁：仅审计相对 origin/main 的变更文件，发现结构性缺陷即返回退出码 1
python3 scripts/audit_naming.py . --base origin/main --structural-only --fail-on-structural

# 指定 TypeScript 文件命名模式（auto 默认兼容 kebab-case 与单类型 PascalCase，也支持 kebab / pascal）
python3 scripts/audit_naming.py ./src --ts-casing kebab

# 输出 JSON 供自定义工具消费
python3 scripts/audit_naming.py ./src --format json
```

### 自定义忽略规则（`.namingignore`）

在仓库根目录或审计目标根目录放置 `.namingignore`（支持标准 glob 语法），或通过 `--ignore <pattern>` 参数传入：

```gitignore
# 生成的绑定文件与历史快照
src/bindings/*
legacy/**
```
