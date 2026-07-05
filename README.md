# AI Launch Demo Cutter

AI Launch Demo Cutter 是一个面向 AI 产品发布视频的半自动剪辑工具。核心逻辑是：给定产品录屏和一段产品描述，AI 自动理解录屏内容、判断重点、生成视频结构，用户只需确认和微调。

## 一句话定位

> 上传完整录屏 → AI 找出重点片段 → 用户确认视频蓝图 → 选择发布风格 → 调整视频 → 生成成片

用户不需要懂剪辑。用户做的事只有三件：提供素材、确认 AI 的判断、微调最终呈现。其余的分析、裁切、脚本组织和渲染由系统自动完成。

## 六步用户流程

```text
1. 上传录屏  ──  上传完整产品录屏 + 填写产品描述
    ↓
2. 选择重点片段  ──  AI 粗筛全片，用户设置 1 个主打片段，最多 2 个辅助片段
    ↓
3. 确认视频方案  ──  用 Storyboard Filmstrip 看到成片骨架和字幕主线
    ↓
4. 选择发布风格  ──  选择这条视频用于首发、路演、社媒或官网的表达方式
    ↓
5. 调整视频  ──  调整文字动效、镜头运动和镜头转场
    ↓
6. 生成成片  ──  预览、下载、复制发布文案
```

**Step 1 — 上传录屏**：上传产品录屏，可以是较长、较杂的完整操作过程。填写两段文本——"这个产品是做什么的"和"最想让观众记住什么"。告诉 AI 产品方向，剩下的交给它。

**Step 2 — 选择重点片段**：AI 对完整录屏做粗抽帧分析，生成 2-4 个可展示片段。用户只能设置 1 个"主打"，最多加入 2 个"辅助"，其余可略过，也可以给片段添加说明。确认后系统裁切生成 `selected_core_clip.mp4`，后续流水线优先围绕主打片段展开，并参考辅助片段补充证据。

**Step 3 — 确认视频方案**：这一页不再让用户重新选择主打/辅助/略过，而是把 AI 对产品和视频主线的理解可视化。页面顶部展示"AI 智能脚本建议"，用普通语言说明这条视频最该突出什么；主体是 Storyboard Filmstrip，每张分镜卡展示画面缩略图、片段名称、预计时长和字幕草案。用户看到的是最终视频的低保真版本，而不是工程参数。

**Step 4 — 选择发布风格**：选择这条视频的发布风格。当前保留 6 个模板：Product Hunt Clean、YC Demo Day、Twitter Launch、Founder Raw、Before / After、Premium SaaS。每个模板说明它适合的使用场景，例如产品首发、投资人路演、社交媒体、独立开发者真实录屏、强对比产品或 B2B 官网。

**Step 5 — 调整视频**：进入视频动效工作台。页面包含三个子模块：文字动效、镜头运动、镜头转场。当前 MVP 先聚焦文字动效：用户通过顶部胶片切换镜头，在中央实时预览动态草图，在右侧修改字幕内容，并在底部选择动效预设。用户只需要看、比较、选择，不需要配置复杂参数。

**Step 6 — 生成成片**：渲染最终视频。预览后可以下载，也可以返回调整。AI 同时生成发布文案，可一键复制。

## Motion Preset Library 集成关系

主项目和 `motion-preset-library/` 的职责边界如下：

```text
主项目
  理解产品、判断讲什么、生成视频结构、保存用户选择

motion-preset-library
  管理动效来源、筛选适合 Launch Video 的 preset、提供 HyperFrames composition
```

主项目不直接扫描每个动效目录，而是通过 `motion-preset-library/05_registry/presets.json` 读取已入库 preset。前端和项目配置只保存：

```json
{
  "shot_id": "shot_01",
  "text_motion_id": "apple_minimal_reveal_001",
  "shot_motion_id": "product_feature_card_reveal_001",
  "transition_after": "clean-cut",
  "params": {
    "headline": "Plan your perfect trip in seconds."
  }
}
```

这样主项目只关心“这个镜头选了哪个 preset，以及传入哪些文案参数”；真正的 composition、预览图、预览视频、可编辑参数和版权备注由 Motion Preset Library 维护。

## 快速使用

```bash
# 启动 UI 服务
python3 scripts/serve_ui.py 5177
```

打开浏览器访问 `http://127.0.0.1:5177`，按六步流程操作即可。

已有分析数据（`demo.mov`）可直接加载，无需重新上传。

## 项目结构

```text
.
├── README.md
├── MVP_Product_Brief_v1.md
├── ui_prototype/
│   └── index.html              # 六步主流程前端页面
├── scripts/
│   ├── serve_ui.py             # UI 后端服务（HTTP API）
│   ├── generate_clip_selection.py
│   ├── generate_event_log_glm.py
│   ├── generate_director_brief.py
│   ├── generate_director_brief_llm.py
│   ├── generate_decision_llm.py
│   ├── generate_decision.py
│   ├── generate_value_track.py
│   ├── render_from_decision.py
│   └── render_from_project_state.py # 基于统一项目状态渲染最终成片
├── schemas/
│   ├── clip_selection.schema.json
│   ├── event_log.schema.json
│   ├── director_brief.schema.json
│   ├── edit_decision.schema.json
│   └── value_track.schema.json
├── prompts/
│   ├── step_a_video_understanding.md
│   ├── step_b_director_brief.md
│   ├── step_c_edit_decision.md
│   └── step_d_value_track.md
├── examples/
├── docs/
│   └── stage1_evaluation.md
├── analysis/
├── replica/
└── tmp/                        # 运行产物：帧图、JSON、渲染视频
```

## 统一项目状态

项目运行时会生成一个统一状态文件：

```text
tmp/ui_pipeline/project_state.json
```

它是主流程后续应该优先消费的项目状态入口，用来把原本分散在多个文件里的信息收拢到一起：

```text
project_input.json       ──  上传素材、产品描述、当前 active video
clip_selection.json      ──  粗筛候选片段和用户选择
event_log.json           ──  视觉事件
director_brief.json      ──  AI 对产品价值和视频主线的理解
edit_decision.json       ──  镜头结构和裁切决策
value_track.json         ──  字幕价值轨
user_edits.json          ──  用户字幕、删除、说明、motion preset 选择
motion-preset-library    ──  可用 HyperFrames composition registry
```

`project_state.json` 的核心结构：

```json
{
  "schema_version": "0.1.0",
  "project_id": "local_default",
  "product": {
    "description": "AI 自动帮用户规划旅行路线。",
    "value_focus": "一键生成完整行程。"
  },
  "source": {
    "raw_video": "tmp/ui_uploads/videos/demo.mov",
    "active_video": "tmp/ui_uploads/clips/selected_core_clip.mp4",
    "active_video_type": "selected_core_clip"
  },
  "pipeline": {
    "uploaded": true,
    "coarse_analyzed": true,
    "clip_selected": true,
    "story_analyzed": true,
    "motion_configured": true,
    "rendered": false
  },
  "shots": [
    {
      "shot_id": "card_value",
      "type": "value_card",
      "text": "几秒生成完整旅行计划",
      "duration": 1.5,
      "text_motion_id": "apple_minimal_reveal_001",
      "transition_after": "clean-cut",
      "render_status": "dirty"
    },
    {
      "shot_id": "seg_001",
      "type": "screen_clip",
      "text": "一键生成完整行程",
      "trim": { "start": 0, "end": 2 },
      "text_motion_id": "ai_data_decode_001",
      "shot_motion_id": "product_feature_card_reveal_001",
      "transition_after": "clean-cut",
      "render_status": "dirty"
    },
    {
      "shot_id": "card_cta",
      "type": "cta_card",
      "text": "Try it now",
      "duration": 1.5,
      "text_motion_id": "apple_minimal_reveal_001",
      "shot_motion_id": "cta_logo_sting_001",
      "render_status": "dirty"
    }
  ],
  "artifacts": {
    "event_log": "tmp/ui_pipeline/event_log.json",
    "edit_decision": "tmp/ui_pipeline/edit_decision.json",
    "render": "tmp/render/ui_generated_hyperframes_final.mp4"
  }
}
```

当前兼容策略：

- 现有流程仍然读写原来的 JSON 和视频文件。
- 每次 `/api/state` 或 `/api/project_state` 被调用时，后端会同步生成最新的 `project_state.json`。
- 当前 `/api/render` 已切换为读取 `project_state.json` 的 `shots[]`，并调用 `scripts/render_from_project_state.py`。
- 旧的 `edit_decision.json`、`director_brief.json`、`value_track.json` 仍作为输入来源，但不再直接决定最终成片；最终渲染以统一状态中的 `source`、`shots`、`motion_assignments` 和 `artifacts` 为准。
- 对于录屏镜头，系统会优先使用 AI 生成的 Launch Video 文案，例如“一键开始生成”“结果可以直接使用”，避免把“setup / reveal / 结果证明”等工程标签或旧测试字幕带进最终视频。只有当用户把字幕标记为 `copy_locked` 时，手写字幕才会覆盖 AI 文案。

推荐 Step 间状态流转：

| Step | 写入/更新 | 下游使用 |
|------|----------|----------|
| Step 1 上传录屏 | `source.raw_video`、产品描述 | Step 2 粗筛 |
| Step 2 选择重点片段 | `source.active_video`、`active_video_type` | Step 3/分析流水线 |
| Step 3 确认视频方案 | `shots[]` 初稿、字幕主线 | Step 5 调整 |
| Step 4 选择发布风格 | `selected_style`（待接入） | preset 推荐 |
| Step 5 调整视频 | `shots[].text_motion_id`、`shot_motion_id`、`text` | Step 6 渲染 |
| Step 6 生成成片 | `artifacts.render`、`pipeline.rendered` | 下载和发布 |

活跃视频选择规则：

```text
selected_core_clip
↓
trimmed_video
↓
最新上传视频
↓
demo.mov
```

## Step 6 渲染入口

最终成片渲染入口：

```bash
python3 scripts/render_from_project_state.py \
  tmp/ui_pipeline/project_state.json \
  --output tmp/render/ui_generated_hyperframes_final.mp4 \
  --workdir tmp/render/ui_generated_segments \
  --quality high \
  --fps 24
```

渲染逻辑：

```text
读取 project_state.shots[]
  ↓
按 shot.type 决定渲染方式
  ↓
value_card / cta_card:
  从 motion-preset-library/05_registry/presets.json 找到 HyperFrames package
  把 shot.text 作为 headline 传入 composition
  ↓
screen_clip:
  从 source.active_video 按 trim.start / trim.end 裁切真实录屏片段
  生成模糊背景 + 居中产品窗口的 Launch 包装画面
  根据 narrative_role / emphasis 加入轻微推进或停留
  使用临时 HyperFrames overlay composition 生成动态字幕层
  通过 chromakey + overlay 把字幕动效合成到录屏上
  ↓
逐镜头生成 shot_001.mp4 / shot_002.mp4 ...
  ↓
ffmpeg 拼接为最终视频
  ↓
输出 render_plan.json 和 quality_checks
```

当前真实合成已经不再只生成纯文字动效镜头：开头主张卡和结尾 CTA 卡由 HyperFrames 渲染，中间产品镜头来自用户上传录屏的真实裁切，并带有产品窗口包装、轻微镜头运动和动态字幕 overlay。`render_plan.json` 会记录每个镜头的 base 视频、overlay 视频、最终片段和 Launch Video 质量自检结果。

`quality_checks` 当前用于检查最终视频是否更接近 Launch Video，而不是普通录屏拼接：

```text
12-25 秒成片时长
包含开头价值主张卡
包含真实产品录屏证明
包含结尾 CTA
每个录屏镜头都有动态字幕 overlay
字幕足够短，能被快速扫读
字幕是价值导向表达，而不是工程标签
没有超过 4 秒的无效长录屏镜头
```

注意：HyperFrames 会启动本地 file server 和浏览器渲染进程。若 UI 服务运行在严格沙箱里，Python 子进程调用 `npx hyperframes render` 可能在 file server 阶段失败；直接在终端运行同一条 `npx hyperframes render ...` 通常是正常的。生产化建议把 HyperFrames 渲染拆成独立 worker 进程，或确保 UI 服务以非沙箱方式运行。

### 镜头间过渡：交叉淡入淡出

最终拼接不再使用简单 concat。`crossfade_videos()` 使用 ffmpeg 的 `xfade` 过滤器链，在每两个相邻镜头之间插入 0.12 秒的淡入淡出过渡。

每个 `xfade` 的 offset 计算公式为 `sum(durations[:i+1]) - (i+1)*0.12`，确保链式过渡中每个 fade 的起始位置正确累加。

### 录屏镜头包装细节

每个 screen_clip 镜头生成时经过以下包装处理：

1. **模糊背景**：原始画面放大至 1920x1080 后使用 `boxblur=24:1`，配合 `eq=brightness=-0.055, saturation=0.82` 降低亮度饱和度
2. **产品窗口**：录屏画面缩至 1660x936（自 1620x912 放大以提升沉浸感），居中放置于 (130,72)
3. **精致边框**：内边框白色 @ `t=2`，外边框黑色 @ `t=3`（自 `t=8` 缩小，更精致）
4. **底部暗角**：两层半透明黑色 drawbox（y=850: blur@0.12 + y=970: blur@0.22），营造沉浸式发布会氛围
5. **镜头运动**：轻微横向摆动，周期 `sin(n/48)`（自 `n/36` 延长），关键镜头振幅 22px，普通镜头 8px

### 预设标签自动隐藏

全部 10 个 HyperFrames composition HTML 统一添加了 `data-empty` CSS + JS 逻辑：当 `eyebrow` 变量为空字符串时，自动隐藏预设名称标签。配合渲染代码中 `"eyebrow": ""` 设置，最终视频中不会出现 "Apple Minimal Reveal"、"CTA Logo Sting" 等工程预设名称。

### 质量检查前端显示

`/api/render` 返回 `quality_checks` 数据。Step 6 成片页下方的质量检查面板会显示通过/失败状态（绿色勾/红色叉）以及得分（如 8/8），用户下载前即可判断成片是否达到发布标准。

### HyperFrames 渲染质量

API 渲染调用 `render_from_project_state.py` 时使用 `--quality high`，HyperFrames 各 composition 以最佳画质输出。对比 `draft` 模式，单帧渲染数据量提升约 1.7x（value card 从 206KB 增至 350KB）。

## 数据流水线（内部）

前端六步流程背后是“核心片段粗筛 + 4 步生成流水线”。这些术语保持在后端和 JSON 中，前端不直接暴露给用户。

```text
完整录屏 + 产品描述
  │
  ▼
Core Clip Selection       ──  粗筛候选片段（clip_selection.json）
  │                           回答 "哪几段适合做 Launch Demo"
  │                           用户设置 1 个主打，最多 2 个辅助
  ▼
selected_core_clip.mp4
  │
  ▼
Step A: Video Understanding  ──  纯视觉事件日志（event_log.json）
  │                           回答 "发生了什么"
  ▼
Step B: Director Brief       ──  导演判断（director_brief.json）
  │                           回答 "什么值得证明"
  ▼
Step C: Edit Decision        ──  剪辑决策（edit_decision.json）
  │                           回答 "怎么展示"
  ▼
Step D: Value Track          ──  价值字幕轨（value_track.json）
  │                           回答 "观众读什么"
  ▼
Storyboard Filmstrip         ──  前端展示层
  │                           把视频方案转为分镜卡、文案卡和 16:9 预览
  ▼
Render                       ──  合成视频
```

## Step 3：Storyboard Filmstrip

Step 3 的产品定位是"让用户看见这条视频的最终内容"。它不是传统时间线，也不是导演术语说明页，而是一个轻量的视频蓝图页。

页面由三部分组成：

```text
AI 智能脚本建议
  ↓
横向分镜胶片 Storyboard Filmstrip
  ↓
16:9 大预览 + 轻量编辑入口
```

Storyboard 里既有录屏片段，也有 AI 派生的文字空镜卡：

| 类型 | 作用 |
|------|------|
| `value_card` | 开头主张，用一句话先告诉观众视频要证明什么 |
| `screen_clip` | 产品录屏片段，展示真实操作、结果和证明画面 |
| `cta_card` | 结尾行动，引导观众试用或继续了解 |

示例脚本文案风格：

> 这条视频最有价值的部分，是用户输入目的地、预算和天数后，AI 立即生成完整三日行程，并进一步展示地图路线。因此，成片应该集中突出「一键生成 → 结果出现 → 路线可用」这条主线。最终视频会采用快速、干净的节奏，让观众在十几秒内明白：这个产品不是一个普通旅行工具，而是一个能直接帮用户完成规划决策的 AI 助手。

## 后端 API

`serve_ui.py` 提供以下接口：

| 端点 | 方法 | 用途 |
|------|------|------|
| `/api/state` | GET | 获取当前完整状态 |
| `/api/upload` | POST | 上传视频和文本输入 |
| `/api/coarse_analyze` | POST | 对完整录屏做粗筛，生成候选核心片段 |
| `/api/select_clip` | POST | 保存主打/辅助选择并裁切 `selected_core_clip.mp4` |
| `/api/analyze` | POST | 执行完整四步流水线 |
| `/api/replan` | POST | 根据用户标注和说明重新生成视频方案 |
| `/api/render` | POST | 渲染成片 |
| `/api/save_highlights` | POST | 保存 Step 2 的主打/辅助/略过标注 |
| `/api/save_note` | POST | 保存事件说明文字 |
| `/api/save_subtitle` | POST | 保存字幕修改 |
| `/api/merge_segment` | POST | 删除/合并片段 |
| `/api/reset_edits` | POST | 清除所有用户编辑 |
| `/motion-preset-library/presets` | GET | 从 `motion-preset-library` registry 读取可用动效 preset |
| `/motion-preset-library/recommend` | POST | 根据场景、风格和文案推荐 preset |

用户编辑持久化在 `tmp/ui_pipeline/user_edits.json`，刷新不丢失。

## 环境配置

推荐阿里百炼 OpenAI-compatible 配置：

```env
API_KEY=你的百炼 API Key
BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
VISION_MODEL=qwen-vl-plus
DIRECTOR_MODEL=qwen-plus
```

国际站：

```env
BASE_URL=https://dashscope-intl.aliyuncs.com/compatible-mode/v1
```

## 推荐抽帧策略

```bash
--interval 3 --max-frames 16
```

| 视频长度 | 粗筛帧数 | 精细帧数 |
| --- | ---: | ---: |
| 30-45s | 8-12 | 14-20 |
| 60s | 12-16 | 20-28 |
| 90s | 16-24 | 28-36 |

## 术语映射

内部 JSON 字段在前端展示时转为用户语言：

| 内部字段 | 前端展示 |
|----------|----------|
| `narrative_role`: `hook` | 开头 |
| `narrative_role`: `setup` | 操作 |
| `narrative_role`: `reveal` | 结果展示 |
| `narrative_role`: `proof` | 证明 |
| `narrative_role`: `ending` | 结尾 |
| `emphasis`: `pause_zoom` | 放大暂停 |
| `emphasis`: `fast_forward` | 加快 |
| `emphasis`: `hold` | 停一下 |
| `proof_strategy` | AI 内部判断 |
| `director_brief` | AI 视频方案 |
| `edit_decision.timeline[]` | 片段列表 / 分镜卡来源 |
| `core_claim` | 开头主张 / AI 智能脚本建议 |
| `audience_reaction` | 观众看完应该感受到 |
| `ignore_points` | 内部弱化点，不在 Step 3 主页面显式展示 |
| `highlight_events` | Step 2 选出的重点片段 |

## 当前已知问题

- Step B/Step C 的 LLM 版还需要更多样本评估
- Event Log 的事件分类质量会影响后续判断
- Step D 当前只有 baseline，还没有 LLM 版
- 镜头间过渡已实现（xfade 0.12s）；配乐和复杂动画暂未支持
- `generate_event_log_glm.py` 名字带 `glm` 但已支持通用 VLM，后续建议重命名
- Storyboard Filmstrip 目前由前端从 `director_brief.json`、`edit_decision.json` 和 `value_track.json` 派生，还没有独立持久化为 `storyboard_cards.json`
- 分镜卡 hover 播放 1-2 秒预览仍是后续能力，当前 MVP 先展示静态缩略图和 16:9 大预览
- 配乐和音频暂未支持

## 下一步建议

1. 增加 `storyboard_cards.json`，让视频蓝图成为稳定的中间产物
2. 分镜卡支持 hover 播放 1-2 秒循环预览
3. Step 2 修改重点后触发增量重跑，减少等待时间
4. 增加局部重新生成能力，例如单条字幕、单段动效、单张文案卡
5. LLM 版 Step D 发布文案生成
6. 用更多 demo 做 baseline / LLM / 人工三方评估
