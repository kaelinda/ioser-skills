# ioser-skills

<p align="center">
  <img src="assets/hero.webp" alt="ioser-skills — UIKit Agent Skills、Liquid Glass 组件与双屏自适应布局概念" width="960">
</p>

<p align="center">
  <strong>面向现代 iOS SDK 的 Agent Skills（UIKit &amp; SwiftUI）</strong><br>
  可复用的迁移与开发指南，覆盖旧项目适配、Liquid Glass 与 iPhone Duo 自适应布局。
</p>

<p align="center">
  <a href="README.md">English</a> · <strong>简体中文</strong><br>
  <a href="#技能">技能</a> · <a href="#安装">安装</a> · <a href="#技能预览">预览</a> · <a href="#演示">演示</a> · <a href="CONTRIBUTING.md">参与贡献</a>
</p>

面向当前 iOS SDK 的 UIKit Agent Skills。每个技能包含 `SKILL.md` 和参考资料，目录遵循 [Agent Skills](https://agentskills.io) 约定。任务指引、脚本和报告模板随所属技能完整打包。

Liquid Glass 和 Duo 两个技能对应 [fwc-swiftui-skills](https://github.com/FloWritesCode/fwc-swiftui-skills) 里的 SwiftUI 技能，内容以 UIKit 自行编写。新增的 Resizability 技能面向已有 App 的审计与迁移。三个技能的正文和示例均为原创，社区方法参考与官方技术依据见 [ATTRIBUTION.md](ATTRIBUTION.md)。

## 技能

| 技能 | 何时使用 |
| --- | --- |
| [uikit-app-resizability](skills/uikit-app-resizability/) | 审计或迁移旧 UIKit 工程：屏幕假设、方向、设备类型、安全区、Scene 生命周期和验证记录；覆盖 Swift 与 Objective-C |
| [uikit-liquid-glass](skills/uikit-liquid-glass/) | iOS 26+ 的 Liquid Glass：`UIGlassEffect`、玻璃按钮配置、系统栏、滚动边缘效果、无障碍回退 |
| [uikit-iphone-duo](skills/uikit-iphone-duo/) | iOS 27.1 SDK 上的可折叠 iPhone（UIKit）：尺寸类别、scene 几何、预留区域、排列、竖向栏、`UIHingeInteraction`、分阶段迁移与 Device Hub 验收 |
| [swiftui-iphone-duo](skills/swiftui-iphone-duo/) | iOS 27.1 SDK 上的可折叠 iPhone（SwiftUI）：容器几何、`NavigationSplitView`、竖向工具栏、`ArrangementView`、预留区域、`onHingeChange`、状态连续性与 Device Hub 验收 |

API 以 Apple 官方文档为准。检索时文档里没有的符号，技能里会标成未核实。截至 2026-10-11，iOS 27.1 的相关符号在文档中仍标为 beta。

### 如何选择

- **旧 UIKit 项目、缩放布局异常、迁移审查：**先用 `uikit-app-resizability`，说明只审计还是执行修改。每个候选项都要有结论：修复、说明原因后保留，或记录待处理事项。
- **UIKit Duo 专项 API、分阶段迁移与验收：**检查基础尺寸和 Scene 假设后，使用 `uikit-iphone-duo`。
- **SwiftUI Duo 适配与验收：**纯 SwiftUI 工程或混合工程中的 SwiftUI 视图，使用 `swiftui-iphone-duo`。
- **玻璃材质和控件：**使用 `uikit-liquid-glass`。

### 审计已有工程

Resizability 技能内置仅依赖 Python 3 标准库的只读扫描器，可读取 Swift、Objective-C、plist 和构建设置文件。它输出候选位置，不修改 App，也不把每个命中直接认定为缺陷。

```bash
python3 skills/uikit-app-resizability/scripts/audit.py /path/to/MyApp
python3 skills/uikit-app-resizability/scripts/audit.py /path/to/MyApp --format json --output /tmp/myapp-resizability.json
```

输出路径必须是新文件，扫描器不会覆盖已有文件。可用 `--exclude 'Vendor/**'` 缩小范围。报告包括文件清单、排除项、配置声明、候选位置和验证状态。文本扫描不能解析最终构建配置，扫描成功也不代表适配通过；请结合[技能流程](skills/uikit-app-resizability/SKILL.md)、[任务参考](skills/uikit-app-resizability/reference.md)与[审计报告模板](skills/uikit-app-resizability/assets/audit-report-template.md)，完成语义判断并填写真实构建和运行证据。

Apple 也提供官方 App Resizability 技能，可通过 `xcrun agent skills export` 导出与本机 Xcode 匹配的版本。本项目提供自行编写的 UIKit 流程和工具，不收录 Apple 导出的原文。参见 [Apple 准备指南](https://developer.apple.com/iphone-duo/prepare/)与[本次来源记录](ATTRIBUTION.md#app-resizability-workflow)。

## 技能预览

> 本 README 中的图片为 AI 生成的概念宣传图，不是示例 App 的运行截图，也不是 Apple 官方产品图片。设备外观与界面组合仅作概念展示；API 核实情况及 SDK 要求请以技能正文和参考文档为准。

### UIKit Liquid Glass

<a href="skills/uikit-liquid-glass/">
  <img src="assets/uikit-liquid-glass.webp" alt="uikit-liquid-glass — UIKit 玻璃控件、系统栏与无障碍回退的概念宣传图" width="800">
</a>

围绕 UIKit 的玻璃材质、按钮配置、系统栏、滚动边缘行为与无障碍回退，提供可复用的开发指导。

[阅读技能](skills/uikit-liquid-glass/SKILL.md) · [API 参考](skills/uikit-liquid-glass/reference.md)

### UIKit iPhone Duo

<a href="skills/uikit-iphone-duo/">
  <img src="assets/uikit-iphone-duo.webp" alt="uikit-iphone-duo — 双屏设备自适应布局、scene 几何与预留区域的概念宣传图" width="800">
</a>

涵盖尺寸类别、scene 几何、预留区域、排列方式、竖向栏与铰链交互，帮助组织自适应 UIKit 布局。

[阅读技能](skills/uikit-iphone-duo/SKILL.md) · [API 参考](skills/uikit-iphone-duo/reference.md)

## 演示

[Demos/UIKitDemo](Demos/UIKitDemo) 和 [Demos/SwiftUIDemo](Demos/SwiftUIDemo) 是对照技能规则的小 App。部署目标是 iOS 18。iOS 26 的符号用 `#available`。iOS 27.1 专属符号通过 `Debug-27.1` 配置启用：target 级 xcconfig 在 `DEBUG` 之后追加 `IOS27_1_SDK`（只可在 Xcode 27.1 SDK 下使用）；Swift 6.4 无法区分 Xcode 27 与 27.1。用 Xcode 打开 `.xcodeproj`，或用 XcodeGen 根据 `project.yml` 重新生成。说明见 [Demos/README.md](Demos/README.md)。

## 安装

用 [skills CLI](https://github.com/vercel-labs/skills) 安装整包或单个技能：

```bash
npx skills add kaelinda/ioser-skills

npx skills add kaelinda/ioser-skills --skill uikit-app-resizability
npx skills add kaelinda/ioser-skills --skill uikit-liquid-glass
npx skills add kaelinda/ioser-skills --skill uikit-iphone-duo
npx skills add kaelinda/ioser-skills --skill swiftui-iphone-duo
```

CLI 会把技能复制到 Cursor、Claude Code、Codex 以及其他受支持代理使用的目录。

### 手动复制

```bash
git clone https://github.com/kaelinda/ioser-skills.git
```

按代理把需要的技能目录拷进去：

| 代理 | 目标目录 |
| --- | --- |
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.codex/skills/` |
| Cursor | `~/.cursor/skills/` |
| 读取共享布局的其他代理 | `~/.agents/skills/` |

```bash
cp -R ioser-skills/skills/uikit-liquid-glass ~/.claude/skills/
cp -R ioser-skills/skills/uikit-app-resizability ~/.codex/skills/
cp -R ioser-skills/skills/uikit-iphone-duo ~/.codex/skills/
cp -R ioser-skills/skills/uikit-liquid-glass ~/.cursor/skills/
```

请复制完整技能目录，包括其中的 `references/`、`scripts/` 和 `assets/`。仓库里的 `.agents/skills/` 是 `skills/` 的完整镜像，方便直接发现技能；仓库校验器会递归检查文件内容一致性和本地引用完整性。

Liquid Glass 需要带 iOS 26 的 SDK。Duo 相关符号需要带 iOS 27.1 的 SDK。本仓库包含 UIKit 和 SwiftUI 示例 App，参见 [Demos/README.md](Demos/README.md)。

## 目录

| 路径 | 用途 |
| --- | --- |
| `skills/<name>/SKILL.md` | 技能入口与执行流程 |
| `skills/<name>/reference.md` | 技术参考或任务索引 |
| `skills/uikit-app-resizability/references/` | 五类迁移任务与原创分类示例 |
| `skills/uikit-app-resizability/scripts/audit.py` | 可独立运行的只读候选扫描器 |
| `skills/uikit-app-resizability/assets/` | 审计报告模板 |
| `.agents/skills/<name>/` | 完整安装镜像 |
| `scripts/tests/` | 校验器、扫描器回归测试及 Swift/Objective-C 样例 |
| `Demos/` | UIKit、SwiftUI 示例与验证计划 |

在仓库根目录执行可移植检查：

```bash
python3 -B -m unittest discover -s scripts/tests -t scripts/tests
python3 -B scripts/validate_repo.py
```

`SKILL.md` 开头是 YAML frontmatter（`name` 与 `description`）。`description` 写清技能做什么、什么时候该用。较长的 API 说明放在 `reference.md`。

## 许可证

MIT。Copyright (c) 2026 Kaelinda。见 [LICENSE](LICENSE)。

参考过的仓库、各自许可证，以及没有照搬的内容，见 [ATTRIBUTION.md](ATTRIBUTION.md)。
