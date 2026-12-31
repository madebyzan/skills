# 手绘架构图技能（`Typed JSON IR → SVG` 编译器）

完全无需生图模型，纯文本大模型即可输出结构严谨、排版专业、带有真实手绘质感的技术架构图。

## 核心特点

- **Typed JSON IR 驱动（`archify.architecture.ir/v3`）**：先从真实代码库梳理分层、进程边界、端口协议与安全不变量，再由前端编译器确定性渲染，杜绝生图模型的文字乱码与连线幻觉。
- **双材质一键切换**：
  - **纯白白板版（默认 `#ffffff`）**：双笔有机墨线、斜线马克笔阴影点缀与标题荧光笔底色。
  - **和纸水彩版（`#f5efe4`）**：克制的矿物水彩晕染与深色手绘墨线。
- **专业级架构排版与交互**：左侧主宿主自上而下严格分层、右侧正交对齐外部信任边界、预留无交叉走线走廊；悬停零闪烁，支持点击查看源码路径、隔离高亮安全链路、复制 JSON IR 与导出矢量 SVG / 2× PNG。

## 快速使用

1. 参考 `SKILL.md` 与 `references/ir-schema.md`，让文本模型基于代码库生成 `archify.architecture.ir/v3` JSON。
2. 将 JSON 替换到 `templates/ir-handdrawn-renderer.html` 中的 `ARCHITECTURE_IR` 常量。
3. 在浏览器打开即可预览、切换白板/水彩模式并导出 SVG 或 2× PNG。
