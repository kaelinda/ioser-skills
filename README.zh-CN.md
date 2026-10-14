# ioser-skills

<p align="center">
  <img src="assets/hero.webp" alt="ioser-skills — UIKit Agent Skills、Liquid Glass 组件与双屏自适应布局概念" width="960">
</p>

<p align="center">
  <strong>面向现代 iOS SDK 的 UIKit Agent Skills</strong><br>
  可复用的开发指南，让 Liquid Glass 界面与 UIKit 自适应布局更有章可循。
</p>

<p align="center">
  <a href="README.md">English</a> · <strong>简体中文</strong><br>
  <a href="#技能">技能</a> · <a href="#安装">安装</a> · <a href="#技能预览">预览</a> · <a href="#演示">演示</a> · <a href="CONTRIBUTING.md">参与贡献</a>
</p>

面向当前 iOS SDK 的 UIKit Agent Skills。每个技能包含 `SKILL.md` 和 `reference.md`，目录遵循 [Agent Skills](https://agentskills.io) 约定。

这里的两个技能对应 [fwc-swiftui-skills](https://github.com/FloWritesCode/fwc-swiftui-skills) 里的 `swiftui-liquid-glass` 与 `swiftui-iphone-duo`，但是用 UIKit 重写的。正文和示例都是新写的，不是那份仓库的译文。

## 技能

| 技能 | 何时使用 |
| --- | --- |
| [uikit-liquid-glass](skills/uikit-liquid-glass/) | iOS 26+ 的 Liquid Glass：`UIGlassEffect`、玻璃按钮配置、系统栏、滚动边缘效果、无障碍回退 |
| [uikit-iphone-duo](skills/uikit-iphone-duo/) | iOS 27.1 SDK 上的可折叠 iPhone：尺寸类别、scene 几何、预留区域、排列、竖向栏、`UIHingeInteraction` |

API 以 Apple 官方文档为准。检索时文档里没有的符号，技能里会标成未核实。截至 2026-10-11，iOS 27.1 的相关符号在文档中仍标为 beta。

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

npx skills add kaelinda/ioser-skills --skill uikit-liquid-glass
npx skills add kaelinda/ioser-skills --skill uikit-iphone-duo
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
cp -R ioser-skills/skills/uikit-iphone-duo ~/.codex/skills/
cp -R ioser-skills/skills/uikit-liquid-glass ~/.cursor/skills/
```

仓库里的 `.agents/skills/` 与 `skills/` 内容相同，方便直接从该路径发现技能。

Liquid Glass 需要带 iOS 26 的 SDK。Duo 相关符号需要带 iOS 27.1 的 SDK。本仓库包含 UIKit 和 SwiftUI 示例 App，参见 [Demos/README.md](Demos/README.md)。

## 目录

```
ioser-skills/
├── README.md
├── README.zh-CN.md
├── assets/
│   ├── hero.webp
│   ├── uikit-liquid-glass.webp
│   └── uikit-iphone-duo.webp
├── LICENSE
├── ATTRIBUTION.md
├── CONTRIBUTING.md
├── skills/
│   ├── README.md
│   └── <skill-name>/
│       ├── SKILL.md
│       └── reference.md
└── .agents/skills/
    └── <skill-name>/    # 与 skills/ 中同名目录内容相同
```

`SKILL.md` 开头是 YAML frontmatter（`name` 与 `description`）。`description` 写清技能做什么、什么时候该用。较长的 API 说明放在 `reference.md`。

## 许可证

MIT。Copyright (c) 2026 Kaelinda。见 [LICENSE](LICENSE)。

参考过的仓库、各自许可证，以及没有照搬的内容，见 [ATTRIBUTION.md](ATTRIBUTION.md)。
