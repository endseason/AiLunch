# AI Launch Demo Cutter · 前端 MVP 设计说明 v1.0

> 目标：给 Codex / 前端开发工具直接使用，生成一套可运行的前端 MVP 页面。  
> 产品定位：把一段产品录屏，变成一条可发布的 Launch Demo 视频。  
> 设计方向：不是剪辑软件，不是 SaaS 后台，而是一个 **AI 导演工作室**。

---

## 0. 一句话产品定义

**AI Launch Demo Cutter 是一个面向技术型 Founder 的 AI 导演工作台：用户上传产品录屏，输入一句产品价值说明，系统自动分析视频重点、生成导演建议、推荐视频风格、产出分镜与镜头结构，并允许用户用低门槛方式微调后生成 Launch Demo 视频。**

---

## 1. 设计风格总纲

### 1.1 风格关键词

整体视觉风格定义为：

> **Cinematic Glassmorphism + Founder Minimalism**

中文可理解为：

> **电影感玻璃拟态 + 创始人极简主义**

目标气质：

- 像一个 AI 影像创作工具，而不是后台系统
- 像一个导演工作室，而不是剪辑软件
- 像 Apple / Linear / MVLAND 的结合
- 高级、安静、酷、少文字、强画面感

---

## 2. 视觉系统

### 2.1 主色调

建议使用深色基底 + 冷色光晕。

```css
:root {
  --bg-main: #060807;
  --bg-panel: rgba(255, 255, 255, 0.08);
  --bg-panel-strong: rgba(255, 255, 255, 0.13);
  --text-main: #F7F7F5;
  --text-secondary: rgba(247, 247, 245, 0.68);
  --text-muted: rgba(247, 247, 245, 0.42);
  --border-glass: rgba(255, 255, 255, 0.14);

  --accent-blue: #55D6FF;
  --accent-purple: #B56CFF;
  --accent-pink: #FF4FD8;
  --accent-green: #7DFFB2;

  --danger: #FF6B6B;
  --warning: #FFB86B;
}
```

### 2.2 背景

页面背景不要使用纯黑。使用：

- 深黑绿色 / 深蓝黑底色
- 大面积模糊光斑
- 冷色渐变
- 低透明噪点纹理

示例：

```css
body {
  background:
    radial-gradient(circle at 50% 10%, rgba(85, 214, 255, 0.24), transparent 32%),
    radial-gradient(circle at 78% 80%, rgba(181, 108, 255, 0.18), transparent 36%),
    radial-gradient(circle at 12% 70%, rgba(255, 79, 216, 0.12), transparent 30%),
    #060807;
}
```

可以额外加一层 `noise overlay`，透明度 0.05-0.08。

### 2.3 卡片风格

所有主要内容使用毛玻璃卡片。

```css
.glass-card {
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.14);
  backdrop-filter: blur(28px);
  border-radius: 28px;
  box-shadow: 0 30px 120px rgba(0, 0, 0, 0.35);
}
```

### 2.4 字体

优先：

```css
font-family:
  Inter,
  "SF Pro Display",
  -apple-system,
  BlinkMacSystemFont,
  "PingFang SC",
  "Microsoft YaHei",
  sans-serif;
```

### 2.5 字体层级

```css
--font-display: 48px;
--font-title: 28px;
--font-section: 20px;
--font-body: 15px;
--font-caption: 12px;
```

设计原则：标题大、正文少、尽量用卡片和视觉结构表达信息。

---

## 3. 交互设计原则

### 3.1 前台不要出现技术术语

禁止在用户界面直接出现：

- Event Log
- Director Brief
- Proof Strategy
- Edit Decision
- Segment
- JSON
- Narrative Role
- Emphasis
- Step A / Step B / Step C

前台替换为：

| 内部概念 | 前台文案 |
|---|---|
| Event Log | 视频片段 / Demo 片段 |
| Director Brief | AI 导演分析 |
| Proof Strategy | 表达方式 / 证明方式 |
| Edit Decision | 视频结构 |
| Segment | 镜头 |
| Emphasis | 画面重点 |
| Highlight Event | 主打片段 |
| Ignore Points | 建议略过 |

### 3.2 用户工作流

```text
上传素材
  ↓
AI 看懂了吗？
  ↓
AI 打算怎么讲？
  ↓
选择什么风格？
  ↓
分镜结构对吗？
  ↓
镜头能不能微调？
  ↓
生成结果
```

### 3.3 交互强度分层

- 第一层：普通用户只需要点确认
- 第二层：稍懂表达的用户可以改文案 / 换风格
- 第三层：高级用户可以调整顺序 / 裁剪片段 / 修改镜头

不要默认暴露高级功能。

---

## 4. 全局页面结构

顶部使用一个固定流程导航：

```text
上传素材 → 导演分析 → 风格模板 → 分镜确认 → 视频编辑 → 结果
```

推荐顶部居中胶囊式步骤条。

```ts
const steps = [
  "上传素材",
  "导演分析",
  "风格模板",
  "分镜确认",
  "视频编辑",
  "结果"
]
```

样式：

- 当前步骤：白色半透明高亮
- 已完成步骤：低透明
- 未完成步骤：更低透明
- 不使用传统后台面包屑

---

## 5. 页面一：上传素材页

### 5.1 页面目标

让用户低压力地完成两个输入：

1. 上传产品录屏
2. 输入产品价值说明

### 5.2 页面布局

居中大标题：

```text
让产品被看懂
```

副标题：

```text
上传一段产品录屏，AI 导演会帮你提炼重点、设计分镜，并生成可发布的 Launch Demo。
```

中心大上传卡片：

```text
点击 / 拖拽上传产品录屏

支持 MP4 / MOV
建议 30-60 秒
只展示一个完整任务流程
```

上传卡片下方：

```text
一句话介绍你的产品
[ AI 自动帮用户规划旅行路线 ]

你最想让观众记住什么？（可选）
[ 不用查攻略，一键生成完整行程 ]
```

底部主按钮：

```text
开始分析
```

### 5.3 上传区域交互

- 拖拽文件时卡片边框发光
- 上传后显示文件名、时长、大小
- 自动生成视频缩略图
- 不在此页展示复杂设置

---

## 6. 页面二：Demo Track / 素材轨道页

### 6.1 页面目标

让用户直观看到 AI 如何拆解他的录屏，并允许用户标记重点、裁剪无关片段、添加价值说明。

### 6.2 页面标题

```text
AI 已读懂你的 Demo
```

副标题：

```text
你可以标记最想主打的片段，也可以删掉不重要的部分。
```

### 6.3 轨道视觉

使用类似音频波形的视觉，但内容是视频事件轨道。

```text
00:00 ───────────────────────────── 00:38

[输入参数] [点击生成] [行程出现] [地图展示] [导航细节]
   普通       重点       高光        证明       建议略过
```

每段 Event 用一个胶囊卡片表示。

### 6.4 Event 卡片字段

每个片段显示：

```text
输入参数
00:03 - 00:09
AI 识别：用户输入目的地、预算和天数
```

状态标签：普通 / 重点 / 高光 / 证明 / 建议略过。

### 6.5 用户操作

每个片段 hover 后出现：

```text
设为重点
略过
裁剪
添加说明
```

### 6.6 添加价值说明

用户点击“添加说明”后，在片段下方出现输入框：

```text
这里为什么重要？

[ 这里想表达：用户只需要输入很少参数，就能生成完整方案 ]
```

这条说明会作为后续 AI 导演分析的输入。

### 6.7 裁剪交互

MVP 不需要专业剪辑器。只做：

- 拖拽左右边缘调整片段范围
- 点击“略过”隐藏片段
- 点击“恢复”重新加入

---

## 7. 页面三：导演分析页

### 7.1 页面目标

把内部 Director Brief 翻译成用户能理解的“导演分析”。页面不要暴露技术字段。

### 7.2 页面结构

- 上方：基础信息卡片
- 中间：导演分析总结
- 右侧或下方：关键词与推荐处理方式

### 7.3 基础信息卡片

显示：

```text
原始时长：38 秒
建议成片：12 秒
主打内容：一键生成旅行行程
推荐节奏：快速 / 清晰 / 轻量
观众感受：简单、可信、想试试
```

### 7.4 导演分析文案模板

```text
这条视频最有价值的部分，是用户输入目的地、预算和天数后，AI 立即生成完整三日行程，并进一步展示地图路线。

因此，成片不应该平均展示所有操作，而应该集中突出“一键生成 → 结果出现 → 路线可用”这条主线。地图多视角切换和导航滚动细节会削弱节奏，建议作为次要内容略过。

最终视频会采用快速、干净的节奏，让观众在十几秒内明白：这个产品不是一个普通旅行工具，而是一个能直接帮用户完成规划决策的 AI 助手。
```

### 7.5 可编辑项

导演分析中关键字段可以内联编辑：

- 主打内容
- 观众感受
- 建议略过
- 推荐节奏

但 UI 上不要显示为表单，而是显示为可点击文本标签。

### 7.6 关键词标签

例如：

```text
简单
可信
一键完成
路线可用
快速决策
```

样式：半透明胶囊标签。

---

## 8. 页面四：风格模板页

### 8.1 页面目标

让用户选择视频处理风格。不是艺术滤镜，而是 Launch Demo 的表达模板。

### 8.2 页面标题

```text
选择你的 Launch 风格
```

副标题：

```text
不同场景需要不同节奏。你可以先选一种，后续仍可调整。
```

### 8.3 模板列表

#### 1. Product Hunt Clean

适合：AI SaaS / 效率工具 / 开发者工具  
特点：白底、清晰字幕、轻量动效、快速节奏

#### 2. YC Demo Day

适合：融资路演 / Demo Day / 投资人观看  
特点：重点更克制，结果展示更清楚，强调可信度

#### 3. Twitter Launch

适合：X / LinkedIn / Build in Public  
特点：前三秒更强钩子，字幕更短，节奏更快

#### 4. Apple Style

适合：高审美消费级 AI 产品  
特点：留白、慢一点、强调质感和结果

#### 5. Founder Raw

适合：独立开发者 / 早期 MVP  
特点：保留真实录屏感，不过度包装

#### 6. Before / After

适合：设计、图片、视频、PPT、自动化类产品  
特点：强对比，突出使用前后的变化

### 8.4 模板卡片结构

```text
[缩略预览图]

Product Hunt Clean

适合 AI SaaS / 效率工具

节奏：快
字幕：少
动效：轻
```

### 8.5 交互

- 点击模板后卡片发光
- 显示“已选择”
- 可以点击“预览风格”
- 切换风格会重新计算分镜和镜头建议

---

## 9. 页面五：分镜确认页

### 9.1 页面目标

让用户确认视频结构，而不是进入复杂编辑。

### 9.2 页面标题

```text
AI 为你生成了 4 个场景
```

副标题：

```text
确认这条视频要怎么讲。你可以修改文案、换风格或重新生成某个场景。
```

### 9.3 场景类型

默认生成 4 类场景：

```text
Scene 1：价值钩子
Scene 2：产品演示
Scene 3：结果揭晓
Scene 4：行动召唤
```

### 9.4 Scene 1：价值钩子

用途：告诉观众为什么要继续看。  
示例文案：

```text
旅行规划，不该从十几个网页开始。
```

表现方式：文字动效 + 模糊产品界面背景。

### 9.5 Scene 2：产品演示

用途：展示真实操作过程。  
示例文案：

```text
输入目的地、预算和天数。
```

表现方式：录屏包装 + 局部放大。

### 9.6 Scene 3：结果揭晓

用途：证明产品真的完成任务。  
示例文案：

```text
三日行程，一键生成。
```

表现方式：暂停 + 放大 + 短字幕。

### 9.7 Scene 4：行动召唤

用途：引导用户下一步。  
示例文案：

```text
Try it today.
```

表现方式：极简文字 + Logo / URL。

### 9.8 场景卡片结构

每个场景是一张横向大卡片：

```text
Scene 1
价值钩子

[缩略图]

文案：旅行规划，不该从十几个网页开始。
风格：Clean Hook
时长：2 秒

[编辑文案] [换风格] [重新生成]
```

---

## 10. 页面六：简易视频编辑页

### 10.1 页面目标

给用户一个低门槛的最终调整界面。不是完整剪辑软件。

### 10.2 页面布局

```text
左侧：素材片段列表
中间：视频预览
右侧：当前镜头设置
底部：简易轨道
```

### 10.3 左侧：素材片段列表

显示 AI 已生成 / 截取的素材：

```text
Hook 文字片段
输入参数录屏
点击生成录屏
结果出现录屏
地图路线录屏
CTA 文字片段
```

每个素材是缩略图卡片，可拖入底部轨道。

### 10.4 中间：视频预览

显示当前镜头效果。支持：

- 播放 / 暂停
- 当前字幕覆盖
- 当前放大区域预览
- 毛玻璃背景预览
- 当前模板风格预览

### 10.5 右侧：镜头设置

只提供 4 个设置：

#### 字幕内容

```text
[ 一键完成 ]
```

#### 文字动效

```text
Fade In
Slide Up
Typewriter
Pop
Minimal Reveal
```

#### 画面重点

```text
无处理
突出按钮
突出结果
加快等待
停一下让人看清
```

#### 时长

```text
1s / 2s / 3s / 自定义
```

### 10.6 底部：简易轨道

不是专业 NLE。显示：

```text
[Hook] [输入] [点击] [结果] [地图] [CTA]
```

用户可以：拖拽调整顺序、点击选中镜头、拖拽边缘调整时长、删除、复制。

---

## 11. 页面七：结果页

### 11.1 页面目标

极简输出。

### 11.2 页面结构

大标题：

```text
你的 Launch Demo 已生成
```

中心视频播放器。

下方按钮：

```text
保存
下载
重新生成
复制发布文案
分享
```

### 11.3 发布文案

结果页可以自动生成一段发布文案：

```text
不再手动查攻略。这个 AI 可以根据目的地、预算和天数，一键生成完整旅行计划。
```

按钮：

```text
复制发布文案
```

---

## 12. 核心组件清单

### 12.1 Layout

```text
AppShell
TopNav
StepProgress
GlassCard
AuroraBackground
```

### 12.2 Upload

```text
UploadDropzone
ProductDescriptionInput
ValueFocusInput
UploadedVideoSummary
```

### 12.3 Demo Track

```text
DemoTrack
EventClip
ClipMarker
ClipAnnotationInput
TrimHandle
```

### 12.4 Director Analysis

```text
AnalysisSummaryCard
MetricCard
AudienceKeywordTags
EditableInsightText
IgnorePointList
```

### 12.5 Style Template

```text
StyleTemplateGrid
StyleTemplateCard
StylePreviewModal
```

### 12.6 Storyboard

```text
SceneCard
SceneThumbnail
SceneCopyEditor
SceneStyleSelector
RegenerateSceneButton
```

### 12.7 Editor

```text
AssetPanel
PreviewCanvas
ShotSettingsPanel
SimpleTimeline
TimelineClip
MotionPresetSelector
SubtitleEditor
```

### 12.8 Result

```text
ResultPlayer
ExportActions
LaunchCopyCard
```

---

## 13. 前端数据结构建议

### 13.1 Project

```ts
interface Project {
  id: string
  name: string
  videoFile?: File
  videoUrl?: string
  productDescription: string
  valueFocus?: string
  currentStep: AppStep
  analysis?: DirectorAnalysis
  selectedStyle?: LaunchStyle
  events: DemoEvent[]
  scenes: Scene[]
  shots: Shot[]
}
```

### 13.2 AppStep

```ts
type AppStep =
  | "upload"
  | "analysis"
  | "style"
  | "storyboard"
  | "editor"
  | "result"
```

### 13.3 DemoEvent

```ts
interface DemoEvent {
  id: string
  label: string
  start: number
  end: number
  description: string
  status: "normal" | "focus" | "highlight" | "proof" | "ignored"
  userNote?: string
}
```

### 13.4 DirectorAnalysis

```ts
interface DirectorAnalysis {
  originalDuration: number
  suggestedDuration: number
  mainMessage: string
  rhythm: "fast" | "clean" | "calm" | "premium"
  audienceKeywords: string[]
  summaryText: string
  ignorePoints: string[]
}
```

### 13.5 LaunchStyle

```ts
interface LaunchStyle {
  id: string
  name: string
  description: string
  bestFor: string[]
  rhythm: string
  subtitleDensity: string
  motionIntensity: string
  previewImage?: string
}
```

### 13.6 Scene

```ts
interface Scene {
  id: string
  type: "value_hook" | "product_demo" | "result_reveal" | "cta"
  title: string
  purpose: string
  copy: string
  duration: number
  thumbnail?: string
  stylePreset: string
}
```

### 13.7 Shot

```ts
interface Shot {
  id: string
  sceneId: string
  sourceEventId?: string
  type: "text" | "screen_recording" | "result" | "cta"
  title: string
  subtitle?: string
  start?: number
  end?: number
  duration: number
  motionPreset: MotionPreset
  focusMode: FocusMode
}
```

### 13.8 MotionPreset

```ts
type MotionPreset =
  | "none"
  | "fade_in"
  | "slide_up"
  | "typewriter"
  | "pop"
  | "minimal_reveal"
```

### 13.9 FocusMode

```ts
type FocusMode =
  | "none"
  | "focus_button"
  | "focus_result"
  | "speed_up_waiting"
  | "hold_for_reading"
```

---

## 14. Codex 开发任务拆解

### Sprint 1：静态页面与视觉风格

目标：做出完整视觉风格，不接后端，使用 mock data。

任务：

1. 创建 Vite + React + TypeScript 项目
2. 实现 AuroraBackground
3. 实现 AppShell + StepProgress
4. 实现 6 个页面的静态布局
5. 使用 mock project data 跑通页面切换

### Sprint 2：上传与 Demo Track

目标：用户可以上传视频，视频信息显示，mock event track 可视化。

任务：

1. UploadDropzone 支持拖拽
2. 读取视频 file name / size / duration
3. 显示 DemoTrack
4. EventClip 支持状态切换：focus / ignored / highlight
5. 支持添加 userNote

### Sprint 3：导演分析与风格选择

目标：展示 AI 分析结果，可编辑主要信息，可选择风格模板。

任务：

1. AnalysisSummaryCard
2. MetricCard
3. AudienceKeywordTags
4. EditableInsightText
5. StyleTemplateGrid
6. StyleTemplateCard 选中态

### Sprint 4：分镜确认

目标：用户能看到 4 个 Scene，能修改文案，能换风格，能重新生成单个 Scene 的 mock 版本。

任务：

1. SceneCard
2. SceneCopyEditor
3. SceneStyleSelector
4. RegenerateSceneButton
5. 拖拽调整 Scene 顺序

### Sprint 5：简易编辑器

目标：形成低门槛编辑体验。

任务：

1. AssetPanel
2. PreviewCanvas
3. ShotSettingsPanel
4. SimpleTimeline
5. TimelineClip 拖拽排序
6. SubtitleEditor
7. MotionPresetSelector
8. FocusModeSelector

### Sprint 6：结果页

目标：生成一个“完成感”很强的结果页。

任务：

1. ResultPlayer
2. ExportActions
3. LaunchCopyCard
4. 返回编辑 / 重新生成不同风格

---

## 15. Mock 数据

### 15.1 Demo Events

```ts
const mockEvents: DemoEvent[] = [
  {
    id: "evt_001",
    label: "进入产品页面",
    start: 0,
    end: 3,
    description: "用户进入 AI 旅行规划页面。",
    status: "normal"
  },
  {
    id: "evt_002",
    label: "输入参数",
    start: 3,
    end: 9,
    description: "用户输入目的地、预算和天数。",
    status: "focus"
  },
  {
    id: "evt_003",
    label: "点击生成",
    start: 9,
    end: 12,
    description: "用户点击开始规划按钮。",
    status: "highlight"
  },
  {
    id: "evt_004",
    label: "行程出现",
    start: 12,
    end: 15,
    description: "系统生成完整三日行程。",
    status: "highlight"
  },
  {
    id: "evt_005",
    label: "地图展示",
    start: 15,
    end: 18,
    description: "系统展示动态地图路线。",
    status: "proof"
  },
  {
    id: "evt_006",
    label: "导航滚动",
    start: 33,
    end: 38,
    description: "用户滚动查看详细导航步骤。",
    status: "ignored"
  }
]
```

### 15.2 Director Analysis

```ts
const mockAnalysis: DirectorAnalysis = {
  originalDuration: 38,
  suggestedDuration: 12,
  mainMessage: "一键生成旅行行程",
  rhythm: "clean",
  audienceKeywords: ["简单", "可信", "一键完成", "路线可用"],
  summaryText:
    "这条视频最有价值的部分，是用户输入目的地、预算和天数后，AI 立即生成完整三日行程，并进一步展示地图路线。因此，成片不应该平均展示所有操作，而应该集中突出“一键生成 → 结果出现 → 路线可用”这条主线。",
  ignorePoints: ["地图多视角切换", "详细导航滚动"]
}
```

### 15.3 Style Templates

```ts
const mockStyles: LaunchStyle[] = [
  {
    id: "product_hunt_clean",
    name: "Product Hunt Clean",
    description: "清晰、快速、适合产品首发。",
    bestFor: ["AI SaaS", "效率工具", "开发者工具"],
    rhythm: "快",
    subtitleDensity: "少",
    motionIntensity: "轻"
  },
  {
    id: "yc_demo_day",
    name: "YC Demo Day",
    description: "克制、可信、适合路演。",
    bestFor: ["融资路演", "Demo Day", "投资人观看"],
    rhythm: "中",
    subtitleDensity: "少",
    motionIntensity: "中"
  },
  {
    id: "twitter_launch",
    name: "Twitter Launch",
    description: "前三秒强钩子，适合社交传播。",
    bestFor: ["X", "LinkedIn", "Build in Public"],
    rhythm: "很快",
    subtitleDensity: "中",
    motionIntensity: "中"
  },
  {
    id: "apple_style",
    name: "Apple Style",
    description: "留白、精致、强调质感。",
    bestFor: ["消费级 AI 产品", "高审美产品"],
    rhythm: "慢",
    subtitleDensity: "极少",
    motionIntensity: "轻"
  }
]
```

---

## 16. 页面动效建议

### 16.1 全局动效

- 页面切换：轻微 fade + slide up
- 卡片出现：staggered animation
- hover：轻微上浮 2-4px
- 选中：边框发光 + 背景增强
- 拖拽：卡片透明度 0.7 + 放大 1.02

### 16.2 上传页动效

- 上传区域 hover 时发光
- 拖拽进入时背景光斑增强
- 上传完成后卡片从上传态变为文件态

### 16.3 Demo Track 动效

- EventClip 从左到右依次出现
- 高光片段带轻微 pulse
- ignored 片段透明度降低

### 16.4 风格模板动效

- 卡片 hover 时预览图轻微 zoom
- 选中后出现发光边框
- 切换模板时 Storyboard 缩略图轻微刷新

### 16.5 编辑页动效

- 选中 timeline clip 时，preview canvas 同步高亮
- 切换 motion preset 时，预览区域播放 1 次短动效

---

## 17. 响应式要求

MVP 优先桌面端。

最低适配：

```text
1440px+
```

次级适配：

```text
1024px+
```

移动端暂不作为 MVP 优先级。

---

## 18. 不要做的功能

MVP 禁止开发：

- 登录注册
- 项目列表
- 支付
- 完整多轨剪辑
- 音频编辑
- 字幕逐字编辑
- 帧级精修
- 多人协作
- 复杂导出格式
- 素材库管理

---

## 19. 最终体验判断标准

前端 MVP 成功的标准不是功能多。

而是用户是否能在 3 分钟内理解：

```text
AI 已经看懂我的产品
AI 知道这条视频该主打什么
AI 给出的分镜结构合理
我可以很容易改文案和顺序
最终视频可以生成
```

---

## 20. 产品最终气质

用户打开后第一感受应该是：

```text
这是一个 AI 导演工作室。
```

而不是：

```text
这是一个剪辑软件。
```

也不是：

```text
这是一个 SaaS 后台。
```

核心原则：

```text
少按钮
少术语
大画面
强氛围
卡片化
可视化
轻编辑
强确认感
```
