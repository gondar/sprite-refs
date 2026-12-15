---
name: image-generation
description: Generates professional AI images — Google Nano Banana 3 (gemini-nano-banana-3, through APIYI) by default, GPT image (gpt-image-2) when it does not get it right. ALWAYS invoke this skill when building websites, landing pages, slide decks, presentations, or any task needing visual content. Invoke IMMEDIATELY when you detect image needs - don't wait for the user to ask. This skill handles prompt optimization and aspect ratio selection.
---

<!-- Copied into sprite-refs on 2026-10-12 from the text the owner pasted into a session. The bundled CLI
     (`${CLAUDE_PLUGIN_ROOT}/mcp-server/build/cli.bundle.js`) is NOT in this repo; the sprite pipeline
     (`skill/sprite-pipeline/scripts/gen_image.py`) implements the same model routing through APIYI. -->

# Image Generation Skill

Generate professional AI images — Nano Banana 3 (`gemini-nano-banana-3`) by default, GPT image as the fallback (see Model Selection). How to call Nano Banana 3, what it costs and what it is good at: **`references/nano-banana-3.md`** — read it before the first call.

## When to Invoke This Skill

Invoke immediately when:

**Web Development**
- Hero sections without images
- Feature illustrations needed
- Placeholder images in code (`placeholder.jpg`, `stock-photo.png`)
- Empty visual sections (`<section class="hero">` without images)
- Landing pages and marketing sites

**Presentations & Documents**
- Cover images and headers
- Conceptual diagrams
- Section dividers

**Applications**
- Onboarding illustrations
- Empty state graphics
- Error page visuals

## Using the CLI

Run the bundled CLI script via bash:

```bash
node "${CLAUDE_PLUGIN_ROOT}/mcp-server/build/cli.bundle.js" \
  --prompt "Your detailed image description" \
  --output "./path/to/output.png" \
  --aspect-ratio "16:9"
```

**In gondar's projects, call Nano Banana 3 with `gen_image.py`** (asset-sheet / sprite-pipeline `scripts/`), not this CLI: the CLI talks to Google and OpenAI directly, while our keys, the `NanoBanana3` group and the cost log are on APIYI. See `references/nano-banana-3.md`.

### Parameters

| Flag | Required | Default | Description |
|------|----------|---------|-------------|
| --prompt, -p | Yes | - | Detailed image description |
| --output, -o | No | auto-generated | Output file path |
| --aspect-ratio, -a | No | 1:1 | 1:1, 16:9, 9:16, 4:3, 3:4, 2:3, 3:2 |
| --model, -m | No | provider default | Model to use; routes the provider (gpt-image*/dall-e* → OpenAI, others → Gemini) |
| --reference-images, -r | No | - | Reference image paths (PNG/JPEG/WebP, repeatable or comma-separated, max 5) |
| --mask | No | - | PNG mask marking the region to repaint; OpenAI only, requires --reference-images |
| --background, -b | No | provider default | auto, transparent or opaque; OpenAI only. `gpt-image-2` refuses `transparent` and is rejected before the request is sent |
| --output-format, -f | No | provider default | png, jpeg or webp; OpenAI only |
| --output-dir, -d | No | current directory | Output directory |

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| GEMINI_API_KEY | At least one of GEMINI_API_KEY / OPENAI_API_KEY | Your Gemini API key |
| OPENAI_API_KEY | At least one of GEMINI_API_KEY / OPENAI_API_KEY | Your OpenAI API key |
| GEMINI_DEFAULT_MODEL | No | Preferred default Gemini model |
| OPENAI_DEFAULT_MODEL | No | Preferred default OpenAI model (default: gpt-image-2) |
| IMAGE_PROVIDER | No | gemini or openai — provider used when --model is omitted |
| MEDIA_PIPELINE_LOG_LEVEL | No | Logging level for stderr diagnostics |

### Output

The CLI outputs JSON:
```json
{"success": true, "filePath": "/path/to/generated-image.png"}
```

Or on error:
```json
{"success": false, "error": "Error message"}
```

### Aspect Ratio Selection

- **16:9** - Hero images, website headers, presentations
- **1:1** - Social media, thumbnails, profile images
- **9:16** - Mobile stories, vertical banners
- **4:3** - Blog posts, general web content
- **3:2** - Photography-style images

## Prompt Crafting

Use this formula for effective prompts:

```
[Style] [Subject] [Composition] [Context/Atmosphere]
```

### Examples

**Hero Image for Tech Startup**
```
Minimalist 3D illustration of abstract geometric shapes floating in space,
soft gradient background from deep purple to electric blue, subtle glow effects,
modern professional aesthetic, wide composition for website header
```

**E-commerce Product**
```
Clean product photography of modern wireless headphones on white marble surface,
soft studio lighting from left, subtle shadows, high-end minimalist aesthetic,
centered composition
```

**Blog Post Header**
```
Aerial photography of winding river through autumn forest, golden hour lighting,
warm color palette with oranges and reds, cinematic wide shot, serene atmosphere
```

**App Illustration**
```
Flat vector illustration of person organizing digital files on floating screens,
soft pastel colors, isometric perspective, clean lines, friendly approachable style
```

## Pattern Detection

**Automatically invoke this skill** when you see:

```html
<!-- Placeholder detection -->
<img src="placeholder.jpg" alt="Hero">
<!-- Action: Invoke skill and generate a custom hero image -->

<!-- Empty visual section -->
<section class="features">
  <h2>Our Features</h2>
  <!-- No images -->
</section>
<!-- Action: Invoke skill to create feature illustrations -->
```

```css
/* Generic stock reference */
.banner { background: url('stock-image.jpg'); }
/* Action: Invoke skill to create a unique background */
```

## Workflow

1. **Detect Need** - Identify visual content requirements (hero, illustrations, backgrounds)
2. **Invoke Skill** - Use the Skill tool with `skill: "image-generation"` immediately
3. **Analyze Context** - Understand project style and brand
4. **Craft Prompt** - Build detailed prompt using the formula above
5. **Generate** - Run the CLI script with optimized parameters
6. **Integrate** - Place image in project with proper references

## Model Selection

The CLI is dual-provider: the `--model` value routes the request — model names starting with `gpt-image` or `dall-e` go to OpenAI, everything else goes to Gemini. When `--model` is omitted, `IMAGE_PROVIDER` picks which provider's default model is used.

**House rule (owner's direction, 2026-12-15): Nano Banana 3 first, GPT as the fallback.** The price matches GPT's (≈ $0.023 for a 1K image, $0.035 at 2K), and it does what GPT cannot: a transparent background, 2K–8K, any of 14 aspect ratios, an edit that changes one thing and leaves the rest untouched. Everything about calling it is in `references/nano-banana-3.md`.

- **Default — `gemini-nano-banana-3`** through APIYI, Gemini native `generateContent` (`skill/asset-sheet/scripts/gen_image.py --model gemini-nano-banana-3`, or `sprite-pipeline`'s identical copy), for design work (mockups, moodboards, style frames, character designs, hero and scene illustrations), asset sheets, and edits. Set `--size` (1K drafts, 2K–4K finals) and `--aspect` explicitly; `--background transparent` returns an RGBA PNG. The APIYI token needs the `NanoBanana3` group with pay-as-you-go priority (see the reference). Fix a single miss by sending the image back with "change ONLY …", not by regenerating.
- **Fallback — OpenAI `gpt-image-2`** when Nano Banana 3 misses twice with an improved prompt. Use quality `medium`. Through APIYI always stream it (`stream: true`, `partial_images: 2`; `--stream 2` in `gen_image.py`): a non-streamed call longer than ~30 s dies with HTTP 502 "upstream request failed" and is still billed, with no way to recover the image. OpenAI sizes are limited to `1024x1024`/`1536x1024`/`1024x1536`; other aspect ratios are mapped to the nearest one. `gpt-image-2` refuses `background: transparent`. `nano-banana-pro` (`gemini-3-pro-image`, $0.09) is the other fallback, for maximum quality. Tell the person when and why you switched.
- **Not for motion.** One Nano Banana 3 call does not draw a coherent walk cycle (measured on the Przybieżeli Lamb: four poses shuffled). Anything that moves goes to `generate-game-gifs` (default) or MiniMax-H3 (`sprite-pipeline`).

## Best Practices

**DO:**
- Include specific style keywords
- Match aspect ratio to intended use
- Describe mood and atmosphere
- Specify color palette for brand consistency

**DON'T:**
- Use vague prompts ("make it look good")
- Ignore where the image will be used
- Skip aspect ratio for specific layouts

## Reference

For advanced prompt techniques: see `references/advanced-prompts.md`.
