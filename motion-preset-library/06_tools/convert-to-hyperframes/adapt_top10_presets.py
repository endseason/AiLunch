#!/usr/bin/env python3
"""Create the first 10 source-backed HyperFrames-ready adapted presets."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "05_registry" / "presets.json"


PRESETS = [
    {
        "id": "apple_minimal_reveal_001",
        "name": "Apple Minimal Reveal",
        "category": "text",
        "subcategory": "mask-reveal",
        "source_ids": ["source_0024", "source_0010"],
        "theme": "minimal",
        "headline": "Launch faster with AI agents",
        "subtitle": "A clean reveal for premium product claims.",
        "best_for": ["premium product launch", "hero title", "value proposition"],
        "visual_style": ["Apple minimal", "clean", "premium"],
        "motion_traits": ["mask reveal", "word stagger", "soft blur", "slow push"],
        "duration": 2.6,
    },
    {
        "id": "linear_saas_word_stagger_001",
        "name": "Linear SaaS Word Stagger",
        "category": "text",
        "subcategory": "word-stagger",
        "source_ids": ["source_0013", "source_0018"],
        "theme": "linear",
        "headline": "Turn demos into launch videos",
        "subtitle": "Calm staggered copy for SaaS product clarity.",
        "best_for": ["AI SaaS", "developer tool", "product launch", "hero title"],
        "visual_style": ["Linear SaaS", "Perplexity clean AI", "premium"],
        "motion_traits": ["word stagger", "clean easing", "subtle scale"],
        "duration": 2.4,
    },
    {
        "id": "vercel_gradient_sweep_001",
        "name": "Vercel Gradient Sweep",
        "category": "text",
        "subcategory": "liquid-gradient",
        "source_ids": ["source_0034", "source_0031"],
        "theme": "gradient",
        "headline": "Ship the story, not just the screen",
        "subtitle": "A luminous sweep for developer-tool announcements.",
        "best_for": ["developer tool", "AI SaaS intro", "hero title"],
        "visual_style": ["Vercel gradient", "premium dark tech", "futuristic glass"],
        "motion_traits": ["gradient sweep", "mask reveal", "glow pass"],
        "duration": 2.8,
    },
    {
        "id": "runway_cinematic_type_001",
        "name": "Runway Cinematic Type",
        "category": "scene",
        "subcategory": "hero-title",
        "source_ids": ["source_0003", "source_0048"],
        "theme": "cinematic",
        "headline": "The product moment, made cinematic",
        "subtitle": "Large atmospheric title card for premium AI launches.",
        "best_for": ["Runway cinematic", "social hook", "premium product launch"],
        "visual_style": ["Runway cinematic", "premium dark tech", "cinematic"],
        "motion_traits": ["large type", "atmospheric background", "slow reveal"],
        "duration": 3.2,
    },
    {
        "id": "ai_data_decode_001",
        "name": "AI Data Decode",
        "category": "text",
        "subcategory": "character-decode",
        "source_ids": ["source_0047", "source_0048"],
        "theme": "decode",
        "headline": "AI agents assemble the cut",
        "subtitle": "Decoded technical typography for intelligent workflows.",
        "best_for": ["AI SaaS intro", "developer tool demo", "feature reveal"],
        "visual_style": ["Cyberpunk data", "Premium dark tech", "futuristic glass"],
        "motion_traits": ["character decode", "data stream", "scan line"],
        "duration": 2.6,
    },
    {
        "id": "cyberpunk_glitch_assemble_001",
        "name": "Cyberpunk Glitch Assemble",
        "category": "text",
        "subcategory": "glitch-assemble",
        "source_ids": ["source_0042", "source_0049"],
        "theme": "glitch",
        "headline": "Stop shipping quiet demos",
        "subtitle": "Fast glitch assembly for social hooks and tech reveals.",
        "best_for": ["social hook", "AI SaaS intro", "developer tool demo"],
        "visual_style": ["Cyberpunk data", "TikTok kinetic", "premium dark tech"],
        "motion_traits": ["glitch", "character assemble", "RGB split"],
        "duration": 1.9,
    },
    {
        "id": "founder_pitch_bold_hook_001",
        "name": "Founder Pitch Bold Hook",
        "category": "text",
        "subcategory": "kinetic-stack",
        "source_ids": ["source_0008", "source_0053"],
        "theme": "bold",
        "headline": "Your demo has three seconds",
        "subtitle": "A punchy founder-style hook for launch posts.",
        "best_for": ["Founder Raw", "social hook", "product launch"],
        "visual_style": ["TikTok kinetic", "Creator economy", "clean"],
        "motion_traits": ["bold hook", "line stack", "fast impact"],
        "duration": 1.8,
    },
    {
        "id": "product_feature_card_reveal_001",
        "name": "Product Feature Card Reveal",
        "category": "scene",
        "subcategory": "feature-reveal",
        "source_ids": ["source_0014", "source_0011"],
        "theme": "cards",
        "headline": "Every feature gets a proof shot",
        "subtitle": "Layered product cards for feature reveal scenes.",
        "best_for": ["feature reveal", "app demo", "AI SaaS"],
        "visual_style": ["Linear SaaS", "Enterprise trust", "premium"],
        "motion_traits": ["card reveal", "UI emphasis", "depth stack"],
        "duration": 3.0,
    },
    {
        "id": "metric_counter_hit_001",
        "name": "Metric Counter Hit",
        "category": "text",
        "subcategory": "metric-counter",
        "source_ids": ["source_0039", "source_0026"],
        "theme": "metric",
        "headline": "10x faster edits",
        "subtitle": "A proof-point counter hit for launch claims.",
        "best_for": ["metric proof", "product launch", "developer tool demo"],
        "visual_style": ["Stripe editorial", "Enterprise trust", "clean"],
        "motion_traits": ["number count", "impact hit", "proof label"],
        "duration": 2.2,
    },
    {
        "id": "cta_logo_sting_001",
        "name": "CTA Logo Sting",
        "category": "scene",
        "subcategory": "cta-scene",
        "source_ids": ["source_0050", "source_0052"],
        "theme": "cta",
        "headline": "Create your launch video",
        "subtitle": "Final CTA sting with brand glow and action line.",
        "best_for": ["CTA", "product launch", "AI SaaS"],
        "visual_style": ["premium", "clean", "futuristic glass"],
        "motion_traits": ["logo sting", "CTA reveal", "soft glow"],
        "duration": 2.4,
    },
]


HTML_TEMPLATE = """<!doctype html>
<html>
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{name}</title>
    <style>
      :root {{
        --brand: #7c5cff;
        --accent: #40e0d0;
        --bg: #080a0f;
        --fg: #ffffff;
        --muted: rgba(255,255,255,.68);
      }}
      html, body {{
        width: 100%;
        height: 100%;
        margin: 0;
        overflow: hidden;
        background: var(--bg);
        font-family: Inter, "SF Pro Display", -apple-system, BlinkMacSystemFont, "PingFang SC", sans-serif;
      }}
      @font-face {{
        font-family: "PingFang SC";
        src: local("PingFang SC");
      }}
      #stage {{
        position: relative;
        width: 1920px;
        height: 1080px;
        overflow: hidden;
        color: var(--fg);
        background:
          radial-gradient(circle at 18% 20%, color-mix(in srgb, var(--brand) 36%, transparent), transparent 28%),
          radial-gradient(circle at 82% 24%, rgba(64,224,208,.22), transparent 25%),
          linear-gradient(135deg, #10131b 0%, #090b10 58%, #121720 100%);
      }}
      .grid {{
        position: absolute;
        inset: 0;
        background-image:
          linear-gradient(rgba(255,255,255,.055) 1px, transparent 1px),
          linear-gradient(90deg, rgba(255,255,255,.055) 1px, transparent 1px);
        background-size: 80px 80px;
        mask-image: linear-gradient(to bottom, rgba(0,0,0,.9), transparent 82%);
        opacity: .38;
      }}
      .orb {{
        position: absolute;
        width: 640px;
        height: 640px;
        border-radius: 50%;
        left: 50%;
        top: 50%;
        transform: translate(-50%, -50%);
        background: radial-gradient(circle, color-mix(in srgb, var(--brand) 40%, transparent), transparent 66%);
        filter: blur(2px);
        opacity: .52;
        animation: pulse var(--duration, 2.4s) ease-in-out both;
      }}
      .wrap {{
        position: absolute;
        inset: 0;
        display: grid;
        place-items: center;
        padding: 120px;
        text-align: center;
      }}
      .content {{
        position: relative;
        max-width: 1320px;
      }}
      .eyebrow {{
        display: inline-flex;
        align-items: center;
        gap: 12px;
        padding: 13px 22px;
        border: 1px solid rgba(255,255,255,.18);
        border-radius: 999px;
        color: var(--muted);
        font-size: 26px;
        opacity: 0;
        transform: translateY(22px);
        animation: fadeUp .55s ease-out .18s forwards;
      }}
      .eyebrow::before {{
        content: "";
        width: 10px;
        height: 10px;
        border-radius: 50%;
        background: var(--accent);
        box-shadow: 0 0 24px var(--accent);
      }}
      h1 {{
        margin: 34px 0 0;
        font-size: 112px;
        line-height: 1.02;
        letter-spacing: 0;
        font-weight: 850;
        text-wrap: balance;
      }}
      .word {{
        display: inline-block;
        margin: 0 15px;
        opacity: 0;
        transform: translateY(82px) scale(.94);
        filter: blur(18px);
        animation: wordIn .72s cubic-bezier(.16,.9,.2,1) forwards;
      }}
      .subtitle {{
        max-width: 920px;
        margin: 34px auto 0;
        color: var(--muted);
        font-size: 34px;
        line-height: 1.28;
        opacity: 0;
        transform: translateY(24px);
        animation: fadeUp .62s ease-out 1.05s forwards;
      }}
      .cards {{
        display: none;
        margin-top: 56px;
        grid-template-columns: repeat(3, 1fr);
        gap: 24px;
      }}
      .card {{
        min-height: 150px;
        padding: 30px;
        text-align: left;
        border: 1px solid rgba(255,255,255,.16);
        border-radius: 24px;
        background: rgba(255,255,255,.08);
        transform: translateY(60px) rotateX(16deg);
        opacity: 0;
        animation: cardIn .65s cubic-bezier(.16,.9,.2,1) forwards;
      }}
      .card strong {{
        display: block;
        font-size: 36px;
        margin-bottom: 10px;
      }}
      .card span {{
        color: var(--muted);
        font-size: 24px;
        line-height: 1.35;
      }}
      .metric-value {{
        display: none;
        font-size: 190px;
        font-weight: 900;
        line-height: .95;
        margin-top: 16px;
        color: var(--fg);
        text-shadow: 0 0 80px color-mix(in srgb, var(--brand) 46%, transparent);
      }}
      .logo {{
        display: none;
        width: 150px;
        height: 150px;
        margin: 0 auto 34px;
        border-radius: 34px;
        background:
          linear-gradient(135deg, rgba(255,255,255,.92), rgba(255,255,255,.28)),
          linear-gradient(135deg, var(--brand), var(--accent));
        box-shadow: 0 30px 100px color-mix(in srgb, var(--brand) 46%, transparent);
        transform: scale(.7) rotate(-12deg);
        opacity: 0;
        animation: logoIn .72s cubic-bezier(.16,.9,.2,1) .14s forwards;
      }}

      body.minimal #stage {{ background: #f6f7fb; color: #101217; }}
      body.minimal #stage .grid {{ opacity: .16; background-image: linear-gradient(rgba(0,0,0,.06) 1px, transparent 1px), linear-gradient(90deg, rgba(0,0,0,.06) 1px, transparent 1px); }}
      body.minimal #stage .orb {{ opacity: .18; }}
      body.minimal .subtitle, body.minimal .eyebrow {{ color: rgba(10,12,18,.62); }}
      body.minimal .word {{ clip-path: inset(0 0 100% 0); animation-name: maskWord; filter: none; }}
      body.linear #stage {{ background: linear-gradient(135deg,#0f1117,#151821 58%,#0c0e13); }}
      body.linear h1 {{ font-size: 104px; font-weight: 780; }}
      body.gradient h1 {{ background: linear-gradient(90deg,#fff,#9be7ff,var(--brand),#fff); -webkit-background-clip: text; color: transparent; background-size: 240% 100%; animation: gradientText 2.8s ease-in-out both; }}
      body.gradient .word {{ filter: none; }}
      body.cinematic #stage {{ background: radial-gradient(circle at 50% 44%, rgba(255,255,255,.16), transparent 28%), linear-gradient(135deg,#050608,#171113,#090a0d); }}
      body.cinematic h1 {{ font-size: 126px; letter-spacing: 0; text-transform: uppercase; }}
      body.decode #stage::after {{ content:""; position:absolute; inset:0; background: repeating-linear-gradient(0deg, rgba(255,255,255,.04) 0 1px, transparent 1px 6px); opacity:.3; animation: scan 2.6s linear both; }}
      body.decode .word {{ font-family: "SF Mono", ui-monospace, Menlo, monospace; animation-name: decodeIn; }}
      body.glitch h1 {{ text-shadow: 5px 0 #ff3b8d, -5px 0 #34d6ff; }}
      body.glitch .word {{ animation-name: glitchIn; filter: none; }}
      body.bold #stage {{ background: #f7f3ea; color: #111; }}
      body.bold h1 {{ font-size: 130px; line-height: .95; text-transform: uppercase; }}
      body.bold .subtitle, body.bold .eyebrow {{ color: rgba(0,0,0,.66); }}
      body.bold .orb, body.bold .grid {{ display:none; }}
      body.cards .cards {{ display: grid; }}
      body.cards .eyebrow,
      body.cards .word,
      body.cards .subtitle,
      body.cards .card {{
        opacity: 1;
        filter: none;
      }}
      body.cards .word,
      body.cards .subtitle {{
        transform: translateY(0) scale(1);
      }}
      body.cards .card:nth-child(1) {{ animation-delay: .8s; }}
      body.cards .card:nth-child(2) {{ animation-delay: 1s; }}
      body.cards .card:nth-child(3) {{ animation-delay: 1.2s; }}
      body.metric .metric-value {{ display:block; animation: metricHit .85s cubic-bezier(.16,.9,.2,1) .52s both; }}
      body.metric h1 {{ font-size: 72px; color: var(--muted); }}
      body.cta .logo {{ display:block; }}
      body.cta h1 {{ font-size: 96px; }}

      @keyframes wordIn {{
        to {{ opacity: 1; transform: translateY(0) scale(1); filter: blur(0); }}
      }}
      @keyframes maskWord {{
        to {{ opacity: 1; transform: translateY(0) scale(1); clip-path: inset(0 0 0 0); }}
      }}
      @keyframes decodeIn {{
        0% {{ opacity: 0; transform: translateY(38px); filter: blur(10px); }}
        40% {{ opacity: .55; text-shadow: 0 0 26px var(--accent); }}
        100% {{ opacity: 1; transform: translateY(0); filter: blur(0); }}
      }}
      @keyframes glitchIn {{
        0% {{ opacity: 0; transform: translateX(-18px) skewX(-10deg); }}
        32% {{ opacity: 1; transform: translateX(12px) skewX(8deg); }}
        46% {{ transform: translateX(-8px) skewX(-4deg); }}
        100% {{ opacity: 1; transform: translateX(0) skewX(0); }}
      }}
      @keyframes fadeUp {{
        to {{ opacity: 1; transform: translateY(0); }}
      }}
      @keyframes pulse {{
        0% {{ opacity: 0; transform: translate(-50%, -50%) scale(.7); }}
        55% {{ opacity: .55; }}
        100% {{ transform: translate(-50%, -50%) scale(1.16); }}
      }}
      @keyframes gradientText {{
        from {{ background-position: 100% 0; }}
        to {{ background-position: 0 0; }}
      }}
      @keyframes scan {{
        from {{ transform: translateY(-80px); }}
        to {{ transform: translateY(80px); }}
      }}
      @keyframes cardIn {{
        to {{ opacity: 1; transform: translateY(0) rotateX(0); }}
      }}
      @keyframes metricHit {{
        0% {{ opacity: 0; transform: scale(.72); filter: blur(18px); }}
        68% {{ opacity: 1; transform: scale(1.06); filter: blur(0); }}
        100% {{ opacity: 1; transform: scale(1); }}
      }}
      @keyframes logoIn {{
        to {{ opacity: 1; transform: scale(1) rotate(0); }}
      }}
    </style>
  </head>
  <body class="{theme}">
    <div id="stage" data-composition-id="{id}" data-width="1920" data-height="1080" data-duration="{duration}" data-start="0">
      <div class="grid"></div>
      <div class="orb"></div>
      <div class="wrap">
        <div class="content">
          <div class="logo"></div>
          <div class="eyebrow" id="eyebrow"></div>
          <h1 id="headline"></h1>
          <div class="metric-value" id="metricValue"></div>
          <p class="subtitle" id="subtitle"></p>
          <div class="cards">
            <div class="card"><strong id="cardOneTitle"></strong><span id="cardOneBody"></span></div>
            <div class="card"><strong id="cardTwoTitle"></strong><span id="cardTwoBody"></span></div>
            <div class="card"><strong id="cardThreeTitle"></strong><span id="cardThreeBody"></span></div>
          </div>
        </div>
      </div>
    </div>
    <script>
      const defaults = {defaults_json};
      function getVars() {{
        const runtime = window.__hyperframes && window.__hyperframes.getVariables ? window.__hyperframes.getVariables() : {{}};
        const params = new URLSearchParams(location.search);
        const query = Object.fromEntries(params.entries());
        return {{...defaults, ...runtime, ...query}};
      }}
      const vars = getVars();
      document.documentElement.style.setProperty("--brand", vars.brand_color || vars.themeColor || defaults.brand_color);
      document.documentElement.style.setProperty("--accent", vars.accent_color || defaults.accent_color);
      document.documentElement.style.setProperty("--duration", (vars.duration || defaults.duration) + "s");
      document.getElementById("eyebrow").textContent = vars.eyebrow || defaults.eyebrow;
      document.getElementById("subtitle").textContent = vars.subtitle || defaults.subtitle;
      document.getElementById("metricValue").textContent = vars.metric || defaults.metric;
      document.getElementById("cardOneTitle").textContent = vars.card_one_title || "Input";
      document.getElementById("cardOneBody").textContent = vars.card_one_body || "Drop in the raw screen recording.";
      document.getElementById("cardTwoTitle").textContent = vars.card_two_title || "Analyze";
      document.getElementById("cardTwoBody").textContent = vars.card_two_body || "Find the proof moments automatically.";
      document.getElementById("cardThreeTitle").textContent = vars.card_three_title || "Launch";
      document.getElementById("cardThreeBody").textContent = vars.card_three_body || "Render a polished launch sequence.";
      const headline = (vars.headline || defaults.headline).trim();
      const words = headline.split(/\\s+/);
      document.getElementById("headline").innerHTML = words.map((word, index) => {{
        const delay = Math.min(index * (Number(vars.stagger || defaults.stagger) || 0.07), 0.72);
        return `<span class="word" style="animation-delay:${{delay}}s">${{word}}</span>`;
      }}).join(" ");
      window.__timelines = window.__timelines || {{}};
      window.__timelines["{id}"] = {{
        seek() {{}},
        pause() {{}},
        play() {{}}
      }};
    </script>
  </body>
</html>
"""


COMPOSITION_STUB = """<!doctype html>
<html>
  <head>
    <meta charset="utf-8" />
    <meta http-equiv="refresh" content="0; url=./index.html" />
    <title>{name} composition entry</title>
  </head>
  <body>
    <a href="./index.html">Open {name}</a>
  </body>
</html>
"""


README_TEMPLATE = """# {name}

Source-backed HyperFrames-ready preset adapted from the collected motion library.

This is an original rewrite inspired by the motion traits of the source records,
not a direct copy of source repository code.

## Source Records

{source_lines}

## Usage

```bash
npx hyperframes render . -o ../../../../04_previews/mp4/{id}.mp4
```

Editable params are in `params.example.json`.
"""


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def source_lines(source_ids: list[str], sources: dict[str, dict]) -> str:
    lines = []
    for source_id in source_ids:
        source = sources.get(source_id, {})
        lines.append(f"- `{source_id}`: {source.get('name', 'unknown')} ({source.get('source_url', '')})")
    return "\n".join(lines)


def upsert_preset(registry: dict, preset: dict) -> None:
    items = registry.setdefault("presets", [])
    for index, item in enumerate(items):
        if item.get("id") == preset["id"]:
            items[index] = {**item, **preset}
            return
    items.append(preset)


def main() -> None:
    sources = {item["id"]: item for item in read_json(ROOT / "05_registry" / "sources.json").get("sources", [])}
    registry = read_json(REGISTRY)
    for item in PRESETS:
        preset_dir = ROOT / "03_hyperframes_adapted" / item["category"] / item["id"]
        preset_dir.mkdir(parents=True, exist_ok=True)
        params = {
            "headline": item["headline"],
            "subtitle": item["subtitle"],
            "eyebrow": item["name"],
            "metric": "10x",
            "brand_color": "#7C5CFF",
            "accent_color": "#40E0D0",
            "duration": item["duration"],
            "stagger": 0.07,
            "card_one_title": "Input",
            "card_one_body": "Raw product screen recording.",
            "card_two_title": "Proof",
            "card_two_body": "AI identifies the high-value moment.",
            "card_three_title": "Output",
            "card_three_body": "A polished launch-ready scene.",
        }
        html = HTML_TEMPLATE.format(
            id=item["id"],
            name=item["name"],
            theme=item["theme"],
            duration=item["duration"],
            defaults_json=json.dumps(params, ensure_ascii=False),
        )
        (preset_dir / "composition.html").write_text(COMPOSITION_STUB.format(name=item["name"]), encoding="utf-8")
        (preset_dir / "index.html").write_text(html, encoding="utf-8")
        write_json(preset_dir / "params.example.json", params)
        write_json(
            preset_dir / "manifest.json",
            {
                "id": item["id"],
                "name": item["name"],
                "category": item["category"],
                "subcategory": item["subcategory"],
                "source_ids": item["source_ids"],
                "duration": item["duration"],
                "aspect_ratios_supported": ["16:9"],
                "composition": "index.html",
                "params_example": "params.example.json",
                "preview_mp4": f"../../../../04_previews/mp4/{item['id']}.mp4",
                "thumbnail": f"../../../../04_previews/thumbnails/{item['id']}.png",
                "status": "adapted",
                "license_note": "Original HyperFrames rewrite inspired by collected sources; source licenses still require review before commercial reuse of any borrowed assets.",
            },
        )
        (preset_dir / "README.md").write_text(
            README_TEMPLATE.format(
                id=item["id"],
                name=item["name"],
                source_lines=source_lines(item["source_ids"], sources),
            ),
            encoding="utf-8",
        )
        upsert_preset(
            registry,
            {
                "id": item["id"],
                "name": item["name"],
                "category": item["category"],
                "subcategory": item["subcategory"],
                "source_ids": item["source_ids"],
                "status": "adapted",
                "best_for": item["best_for"],
                "visual_style": item["visual_style"],
                "motion_traits": item["motion_traits"],
                "tech_stack": ["HTML", "CSS animation", "JavaScript", "HyperFrames"],
                "duration_default": item["duration"],
                "aspect_ratios_supported": ["16:9"],
                "editable_params": params,
                "hyperframes_path": f"03_hyperframes_adapted/{item['category']}/{item['id']}/",
                "preview_mp4": f"04_previews/mp4/{item['id']}.mp4",
                "thumbnail": f"04_previews/thumbnails/{item['id']}.png",
                "commercial_safe": False,
                "license_note": "Original rewrite; source-inspired. Mark commercial_safe only after source/license review and asset audit.",
            },
        )
    registry["updated_at"] = "2026-07-05"
    write_json(REGISTRY, registry)
    print(json.dumps({"adapted": [item["id"] for item in PRESETS]}, indent=2))


if __name__ == "__main__":
    main()
