# handdrawn-architecture-diagram

[English](./README.md) | 简体中文 · [返回 Skills 合集](../../README.zh-CN.md)

面向软件、数据与 AI 系统的生产级手绘工程架构图 [Agent Skill](https://agentskills.io)。将技术报告、设计文档、RFC、README 或口述系统方案，转化为**工程准确、关系清晰、温暖纸感手绘风格**的专业技术插图——对标经典技术书籍插画，拒绝炫光 AI 营销海报。

## 安装

```bash
# 安装到当前项目
npx skills add madebyzan/skills -s handdrawn-architecture-diagram

# 全局安装
npx skills add madebyzan/skills -s handdrawn-architecture-diagram -g
```

## 核心能力

- **渐进式加载主规范 (`SKILL.md`)**：覆盖四大工作模式：
  1. **Direct Diagram Generation（直接出图）**：先做事实建模与拓扑选型，再规划网格留白与视觉系统，最后通过 6 项验收门禁交付。
  2. **Spec-First（先规格后出图）**：针对超过 15 个核心节点或信息模糊的复杂系统，先输出架构简报、总览/详图拆分方案与待确认问题，确认后再绘制。
  3. **Editable / Two-Stage Hybrid（可编辑 / 两段式混合交付）**：面向高文字密度、含中文或需长期维护的工程文档，直接输出可编辑 SVG，或“无字纸感手绘底稿 + 程序化精准排版与连线”两段式合成。
  4. **Technical & Visual Review（架构与视觉审校）**：对照原始资料对既有或 AI 生成的架构图做 `P0`（架构准确性）/ `P1`（信息设计）/ `P2`（视觉执行）分级审计。
- **模块化参考文档 (`references/`)**：
  - `architecture-method.md`：带 `explicit` / `inferred` / `unknown` 证据标记的 YAML 事实建模、6 类架构拓扑选型矩阵、节点与连线语义表、复杂度预算、零臆造铁律与交付前检查表。
  - `visual-language.md`：完整的暖纸手绘设计系统——画布比例、精确色值令牌（`#F7F4EC` 暖象牙纸底、`#202A43` 深墨蓝描边、低饱和靛蓝/鼠尾草绿/陶土橙/灰紫淡彩）、线宽层级、图形语义、字体阶梯、去“AI 味”修正表及 SVG 手绘滤镜指南。
  - `prompt-library.md`：可直接复用的英文通用主提示词、紧凑风格增强段、反向约束块、复杂系统先拆解提示词、两段式无字底稿提示词、生成后技术复核提示词与完整填充示例。
- **模板与端到端示例**：
  - `templates/architecture-brief.md`：出图前事实提取与约束确认简报模板。
  - `examples/support-qa-pipeline.md`：完整端到端示例，演示如何从技术报告提炼多阶段流水线、保留关键分支并剔除指标与臆造组件。

## 核心质量优先级

```text
架构准确性  >  关系可读性  >  信息层级  >  视觉美感
```

- **零臆造**：来源未说明的数据库产品、消息队列、网关、云厂商图标或协议一律不擅自补全。
- **零营销噪音**：默认剔除未经要求的数量、百分比、耗时、KPI 与空泛宣传词。
- **克制的手绘质感**：暖象牙白纸底、细针管笔墨线、极轻自然手绘起伏与严格网格对齐并存，保证目标尺寸下的文字清晰可读。
